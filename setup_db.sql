-- ============================================================
-- HRMS Database Setup Script
-- Run this in MySQL before starting the Django project
-- ============================================================

-- Step 1: Create the database
CREATE DATABASE IF NOT EXISTS hrms_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- Step 2: Create a dedicated user for the app
--         Replace 'hrms_pass' with a strong password of your choice
CREATE USER IF NOT EXISTS 'hrms_user'@'127.0.0.1' IDENTIFIED BY 'hrms_pass';
CREATE USER IF NOT EXISTS 'hrms_user'@'localhost' IDENTIFIED BY 'hrms_pass';

-- Step 3: Grant permissions only on this database
GRANT ALL PRIVILEGES ON hrms_db.* TO 'hrms_user'@'127.0.0.1';
GRANT ALL PRIVILEGES ON hrms_db.* TO 'hrms_user'@'localhost';

FLUSH PRIVILEGES;

-- Verify setup
SHOW DATABASES LIKE 'hrms_db';
SELECT User, Host FROM mysql.user WHERE User = 'hrms_user';

-- ============================================================
-- NOTE: Django migrations will create the actual tables.
-- Run after this script:
--   python manage.py makemigrations
--   python manage.py migrate
-- ============================================================
