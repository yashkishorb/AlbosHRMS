"""
Biometric Device Integration Module
====================================
Device: S-B8CB Biometric Attendance Device
Protocol: TCP/IP via pyzk library
Port: 4370 (default ZKTeco protocol)

This module handles all communication with the fingerprint device.
It connects, fetches attendance logs, maps them to employees,
and inserts new records into the database.
"""

import logging
from datetime import datetime
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)


def get_zk_status_label(punch_type: int) -> str:
    """
    Map ZKTeco punch type integer to human-readable status.

    ZKTeco punch codes:
      0 = Check In
      1 = Check Out
      2 = Break Out
      3 = Break In
      4 = Overtime In
      5 = Overtime Out
    """
    STATUS_MAP = {
        0: 'check-in',
        1: 'check-out',
        2: 'break-out',
        3: 'break-in',
        4: 'overtime-in',
        5: 'overtime-out',
    }
    return STATUS_MAP.get(punch_type, 'check-in')


def sync_attendance_from_device():
    """
    Main sync function.

    Connects to the biometric device, downloads all attendance logs,
    maps device user IDs to employees in the database, and inserts
    new records (skipping duplicates).

    Returns a dict:
    {
        'success': bool,
        'records_fetched': int,
        'records_inserted': int,
        'records_skipped': int,
        'error': str or None,
        'unmapped_ids': list of int (device user IDs not in DB),
    }
    """
    from attendance.models import AttendanceLog, SyncLog
    from employees.models import Employee

    device_ip = settings.BIOMETRIC_DEVICE_IP
    device_port = settings.BIOMETRIC_DEVICE_PORT
    timeout = settings.BIOMETRIC_TIMEOUT

    result = {
        'success': False,
        'records_fetched': 0,
        'records_inserted': 0,
        'records_skipped': 0,
        'error': None,
        'unmapped_ids': [],
    }

    # Build fingerprint_id → Employee lookup map
    employee_map = {
        emp.fingerprint_id: emp
        for emp in Employee.objects.filter(is_active=True)
    }

    zk = None
    conn = None

    try:
        # ── Import pyzk ──────────────────────────────────────────────
        try:
            from zk import ZK, const
        except ImportError:
            result['error'] = (
                "pyzk library is not installed. "
                "Run: pip install pyzk"
            )
            logger.error(result['error'])
            _save_sync_log(result, device_ip, 'failed')
            return result

        logger.info(f"Connecting to biometric device at {device_ip}:{device_port}")

        # ── Connect to device ─────────────────────────────────────────
        zk = ZK(
            device_ip,
            port=device_port,
            timeout=timeout,
            password=0,
            force_udp=False,
            ommit_ping=False
        )
        conn = zk.connect()
        conn.disable_device()  # Pause device during data transfer

        logger.info("Connected to biometric device successfully.")

        # ── Fetch attendance logs ─────────────────────────────────────
        attendances = conn.get_attendance()
        result['records_fetched'] = len(attendances)
        logger.info(f"Fetched {len(attendances)} records from device.")

        # ── Process each log entry ────────────────────────────────────
        for record in attendances:
            device_user_id = int(record.user_id)
            raw_timestamp = record.timestamp  # datetime object from pyzk

            # Make timestamp timezone-aware (IST)
            if timezone.is_naive(raw_timestamp):
                raw_timestamp = timezone.make_aware(raw_timestamp)

            status = get_zk_status_label(record.punch)

            employee = employee_map.get(device_user_id)

            if employee is None:
                if device_user_id not in result['unmapped_ids']:
                    result['unmapped_ids'].append(device_user_id)
                logger.warning(
                    f"No employee found for fingerprint_id={device_user_id}. "
                    f"Please add this employee or update their fingerprint ID."
                )
                result['records_skipped'] += 1
                continue

            # ── Insert or skip duplicate ──────────────────────────────
            log_entry, created = AttendanceLog.objects.get_or_create(
                employee=employee,
                timestamp=raw_timestamp,
                defaults={
                    'device_id': 'S-B8CB',
                    'status': status,
                    'raw_user_id': device_user_id,
                }
            )

            if created:
                result['records_inserted'] += 1
                logger.debug(
                    f"Inserted: {employee.name} @ {raw_timestamp} ({status})"
                )
            else:
                result['records_skipped'] += 1
                logger.debug(
                    f"Skipped duplicate: {employee.name} @ {raw_timestamp}"
                )

        result['success'] = True
        logger.info(
            f"Sync complete — Fetched: {result['records_fetched']}, "
            f"Inserted: {result['records_inserted']}, "
            f"Skipped: {result['records_skipped']}"
        )

    except OSError as e:
        result['error'] = (
            f"Cannot reach device at {device_ip}:{device_port}. "
            f"Check: (1) device is powered on, (2) LAN cable connected, "
            f"(3) laptop and device are on the same network. "
            f"Technical detail: {str(e)}"
        )
        logger.error(result['error'])

    except Exception as e:
        result['error'] = f"Unexpected error during sync: {str(e)}"
        logger.exception("Biometric sync failed with unexpected error.")

    finally:
        # ── Always enable device and disconnect cleanly ───────────────
        if conn is not None:
            try:
                conn.enable_device()
                conn.disconnect()
                logger.info("Disconnected from biometric device.")
            except Exception:
                pass  # Don't raise on cleanup errors

    # ── Save sync audit log ───────────────────────────────────────────
    status_str = 'success' if result['success'] else 'failed'
    if result['success'] and result['unmapped_ids']:
        status_str = 'partial'
    _save_sync_log(result, device_ip, status_str)

    return result


def _save_sync_log(result: dict, device_ip: str, status: str):
    """Save a SyncLog record for audit trail."""
    try:
        from attendance.models import SyncLog
        SyncLog.objects.create(
            records_fetched=result.get('records_fetched', 0),
            records_inserted=result.get('records_inserted', 0),
            records_skipped=result.get('records_skipped', 0),
            status=status,
            error_message=result.get('error') or '',
            device_ip=device_ip,
        )
    except Exception as e:
        logger.error(f"Failed to save SyncLog: {e}")


def test_device_connection():
    """
    Quick connectivity test — does not pull data.
    Returns dict with 'connected' bool and optional 'error'.
    """
    device_ip = settings.BIOMETRIC_DEVICE_IP
    device_port = settings.BIOMETRIC_DEVICE_PORT
    timeout = settings.BIOMETRIC_TIMEOUT

    try:
        from zk import ZK
        zk = ZK(device_ip, port=device_port, timeout=timeout, ommit_ping=False)
        conn = zk.connect()
        conn.disconnect()
        return {'connected': True, 'error': None}
    except ImportError:
        return {'connected': False, 'error': 'pyzk not installed. Run: pip install pyzk'}
    except Exception as e:
        return {'connected': False, 'error': str(e)}
