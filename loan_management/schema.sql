CREATE DATABASE IF NOT EXISTS `loan_system`;
USE `loan_system`;

-- 1. Users table for authentication
CREATE TABLE `users` (
    `user_id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(50) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `role` ENUM('customer', 'admin') NOT NULL DEFAULT 'customer',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 2. Customers table for user profile information
CREATE TABLE `customers` (
    `customer_id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL UNIQUE,
    `full_name` VARCHAR(100) NOT NULL,
    `email` VARCHAR(100) NOT NULL UNIQUE,
    `phone` VARCHAR(20),
    `address` TEXT,
    `credit_score` INT,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`user_id`) REFERENCES `users`(`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 3. LoanProducts table for different types of loans offered
CREATE TABLE `loanproducts` (
    `product_id` INT AUTO_INCREMENT PRIMARY KEY,
    `product_name` VARCHAR(100) NOT NULL,
    `description` TEXT,
    `min_amount` DECIMAL(15, 2) NOT NULL,
    `max_amount` DECIMAL(15, 2) NOT NULL,
    `interest_rate_percent` DECIMAL(5, 2) NOT NULL,
    `max_term_months` INT NOT NULL
) ENGINE=InnoDB;

-- 4. LoanApplications table for requests from customers
CREATE TABLE `loanapplications` (
    `application_id` INT AUTO_INCREMENT PRIMARY KEY,
    `customer_id` INT NOT NULL,
    `product_id` INT NOT NULL,
    `requested_amount` DECIMAL(15, 2) NOT NULL,
    `requested_term` INT NOT NULL, -- in months
    `status` ENUM('pending', 'approved', 'rejected', 'withdrawn') NOT NULL DEFAULT 'pending',
    `application_date` DATE NOT NULL,
    `admin_notes` TEXT,
    FOREIGN KEY (`customer_id`) REFERENCES `customers`(`customer_id`) ON DELETE RESTRICT,
    FOREIGN KEY (`product_id`) REFERENCES `loanproducts`(`product_id`) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 5. Loans table for active, approved loans
CREATE TABLE `loans` (
    `loan_id` INT AUTO_INCREMENT PRIMARY KEY,
    `application_id` INT NOT NULL UNIQUE,
    `disbursed_amount` DECIMAL(15, 2) NOT NULL,
    `final_interest_rate` DECIMAL(5, 2) NOT NULL,
    `term_months` INT NOT NULL,
    `start_date` DATE NOT NULL,
    `status` ENUM('active', 'paid_off', 'defaulted') NOT NULL DEFAULT 'active',
    FOREIGN KEY (`application_id`) REFERENCES `loanapplications`(`application_id`) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 6. PaymentSchedules table for EMI breakdown
CREATE TABLE `paymentschedules` (
    `schedule_id` INT AUTO_INCREMENT PRIMARY KEY,
    `loan_id` INT NOT NULL,
    `due_date` DATE NOT NULL,
    `amount_due` DECIMAL(10, 2) NOT NULL,
    `principal_component` DECIMAL(10, 2) NOT NULL,
    `interest_component` DECIMAL(10, 2) NOT NULL,
    `status` ENUM('pending', 'paid', 'missed') NOT NULL DEFAULT 'pending',
    FOREIGN KEY (`loan_id`) REFERENCES `loans`(`loan_id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 7. Transactions table for actual payments
CREATE TABLE `transactions` (
    `transaction_id` INT AUTO_INCREMENT PRIMARY KEY,
    `loan_id` INT NOT NULL,
    `transaction_date` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `amount_paid` DECIMAL(10, 2) NOT NULL,
    `type` ENUM('payment', 'fee', 'disbursement') NOT NULL,
    `payment_method` VARCHAR(50),
    FOREIGN KEY (`loan_id`) REFERENCES `loans`(`loan_id`) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- 8. Documents table for supporting files
CREATE TABLE `documents` (
    `document_id` INT AUTO_INCREMENT PRIMARY KEY,
    `application_id` INT NOT NULL,
    `document_type` ENUM('id_proof', 'income_proof', 'address_proof', 'other') NOT NULL,
    `file_path` VARCHAR(255) NOT NULL, -- Path to the stored file
    `upload_date` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`application_id`) REFERENCES `loanapplications`(`application_id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 9. Collaterals table for assets securing a loan
CREATE TABLE `collaterals` (
    `collateral_id` INT AUTO_INCREMENT PRIMARY KEY,
    `application_id` INT NOT NULL,
    `asset_type` VARCHAR(100) NOT NULL,
    `estimated_value` DECIMAL(15, 2) NOT NULL,
    `description` TEXT,
    FOREIGN KEY (`application_id`) REFERENCES `loanapplications`(`application_id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 10. Notifications table for user alerts
CREATE TABLE `notifications` (
    `notification_id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL,
    `message` TEXT NOT NULL,
    `is_read` BOOLEAN NOT NULL DEFAULT FALSE,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`user_id`) REFERENCES `users`(`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Insert some sample loan products for the demo
INSERT INTO `loanproducts` (`product_name`, `description`, `min_amount`, `max_amount`, `interest_rate_percent`, `max_term_months`)
VALUES
('Personal Loan', 'A general-purpose loan for your personal needs.', 500.00, 50000.00, 12.5, 60),
('Auto Loan', 'Finance your new or used car purchase.', 5000.00, 75000.00, 7.9, 84),
('Home Mortgage', 'Your dream home is within reach. 30-year fixed rate.', 100000.00, 1000000.00, 6.2, 360);
