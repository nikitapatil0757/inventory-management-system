-- Use the database
USE inventory_system;

-- =========================
-- Employee Table
-- =========================
CREATE TABLE IF NOT EXISTS employee_data (
    empid INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    gender VARCHAR(50),
    dob DATE,
    contact VARCHAR(30),
    employment_type VARCHAR(50),
    education VARCHAR(50),
    work_shift VARCHAR(50),
    address VARCHAR(255),
    doj DATE,
    salary DECIMAL(10,2),
    user_type VARCHAR(50),
    password VARCHAR(50)
);

-- =========================
-- Supplier Table
-- =========================
CREATE TABLE IF NOT EXISTS supplier_data (
    supplier_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    contact VARCHAR(255),
    email VARCHAR(100),
    address VARCHAR(300)
);

-- =========================
-- Category Table
-- =========================
CREATE TABLE IF NOT EXISTS category_data (
    category_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    description VARCHAR(255)
);

-- =========================
-- Product Table (No quantity/stock)
-- =========================
CREATE TABLE IF NOT EXISTS product_data (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    category VARCHAR(100) NOT NULL,
    supplier VARCHAR(100) NOT NULL
);

-- =========================
-- Sales Table
-- =========================
CREATE TABLE IF NOT EXISTS sales_data (
    sale_id INT PRIMARY KEY AUTO_INCREMENT,
    product_id INT,
    quantity INT,
    total_price DECIMAL(10,2),
    sale_date DATETIME,
    FOREIGN KEY (product_id) REFERENCES product_data(product_id) ON DELETE CASCADE ON UPDATE CASCADE
);

-- =========================
-- Tax Table
-- =========================
CREATE TABLE IF NOT EXISTS tax_table (
    id INT PRIMARY KEY AUTO_INCREMENT,
    tax DECIMAL(5,2)
);
