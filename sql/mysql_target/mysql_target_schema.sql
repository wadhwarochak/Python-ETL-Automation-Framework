
-- ============================================================
-- PROJECT: Python ETL Automation Framework
-- DATABASE: retail_etl_target_db
-- PURPOSE: Centralized ETL Target Database
-- MYSQL VERSION: 8.0+
-- ============================================================

CREATE DATABASE IF NOT EXISTS retail_etl_target_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_0900_ai_ci;

USE retail_etl_target_db;


-- ============================================================
-- 1. CUSTOMERS
-- SOURCE: AWS S3 - CSV
-- BUSINESS KEY: customer_id
-- LOAD STRATEGY: INSERT ONLY
-- ============================================================

CREATE TABLE IF NOT EXISTS customers (

    customer_id BIGINT PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    email VARCHAR(150),
    phone VARCHAR(30),
    city VARCHAR(100),
    country VARCHAR(100),

    ingested_at DATETIME(6)
        DEFAULT CURRENT_TIMESTAMP(6)

);


-- ============================================================
-- 2. PRODUCTS
-- SOURCE: AWS S3 - JSON
-- BUSINESS KEY: product_id
-- LOAD STRATEGY: INSERT ONLY
-- ============================================================

CREATE TABLE IF NOT EXISTS products (

    product_id BIGINT PRIMARY KEY,
    product_title VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    price DECIMAL(12,2),
    stock INT,
    brand VARCHAR(100),

    ingested_at DATETIME(6)
        DEFAULT CURRENT_TIMESTAMP(6)

);


-- ============================================================
-- 3. ORDERS
-- SOURCE: REST API
-- API: DummyJSON / Custom Mock API
-- BUSINESS KEY: order_id
-- LOAD STRATEGY: INSERT ONLY
-- ============================================================

CREATE TABLE IF NOT EXISTS orders (

    order_id BIGINT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    total_amount DECIMAL(14,2),
    discounted_total DECIMAL(14,2),
    total_products INT,
    total_quantity INT,

    ingested_at DATETIME(6)
        DEFAULT CURRENT_TIMESTAMP(6)

);


-- ============================================================
-- 4. ORDER ITEMS
-- SOURCE: REST API - NESTED JSON
-- BUSINESS KEY: order_id + line_number
-- LOAD STRATEGY: INSERT ONLY
-- ============================================================

CREATE TABLE IF NOT EXISTS order_items (

    item_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    order_id BIGINT NOT NULL,
    line_number INT NOT NULL,

    product_id BIGINT NOT NULL,
    product_title VARCHAR(255),

    quantity INT,
    unit_price DECIMAL(12,2),
    total_amount DECIMAL(14,2),

    discount_percentage DECIMAL(7,2),
    discounted_total DECIMAL(14,2),

    ingested_at DATETIME(6)
        DEFAULT CURRENT_TIMESTAMP(6),

    UNIQUE KEY uq_order_line
        (order_id, line_number)

);


-- ============================================================
-- 5. PAYMENTS
-- SOURCE: LOCAL MYSQL - retail_source_db.payments
-- BUSINESS KEY: payment_id
-- ADDITIONAL UNIQUE KEY: payment_reference
-- LOAD STRATEGY: INSERT ONLY
-- ============================================================

CREATE TABLE IF NOT EXISTS payments (

    payment_id BIGINT UNSIGNED PRIMARY KEY,

    order_id BIGINT UNSIGNED NOT NULL,

    payment_amount DECIMAL(12,2) NOT NULL,

    payment_method VARCHAR(50),
    payment_status VARCHAR(30),

    payment_reference VARCHAR(100) NOT NULL,

    ingested_at DATETIME(6)
        DEFAULT CURRENT_TIMESTAMP(6),

    UNIQUE KEY uq_target_payment_reference
        (payment_reference)

);


-- ============================================================
-- 6. INVENTORY
-- SOURCE: LOCAL SQL SERVER - retail_source_db.inventory
-- BUSINESS KEY: inventory_id
-- LOAD STRATEGY: INSERT ONLY
-- ============================================================

CREATE TABLE IF NOT EXISTS inventory (

    inventory_id BIGINT PRIMARY KEY,

    product_id BIGINT NOT NULL,
    warehouse_id INT NOT NULL,

    available_quantity INT NOT NULL,
    reserved_quantity INT DEFAULT 0,

    inventory_status VARCHAR(30),

    ingested_at DATETIME(6)
        DEFAULT CURRENT_TIMESTAMP(6)

);


-- ============================================================
-- 7. ETL WATERMARKS
-- PURPOSE: TRACK LAST SUCCESSFUL EXTRACTION POSITION
-- ============================================================

CREATE TABLE IF NOT EXISTS etl_watermarks (

    watermark_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    source_name VARCHAR(100) NOT NULL,
    entity_name VARCHAR(100) NOT NULL,

    last_successful_id BIGINT DEFAULT 0,

    last_successful_timestamp DATETIME(6),

    last_successful_run_id BIGINT,

    updated_at DATETIME(6)
        DEFAULT CURRENT_TIMESTAMP(6)
        ON UPDATE CURRENT_TIMESTAMP(6),

    UNIQUE KEY uq_source_entity
        (source_name, entity_name)

);


-- ============================================================
-- 8. ETL EXECUTION HISTORY
-- PURPOSE: TRACK EACH ETL PIPELINE EXECUTION
-- ============================================================

CREATE TABLE IF NOT EXISTS etl_execution_history (

    run_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    source_name VARCHAR(100) NOT NULL,
    entity_name VARCHAR(100) NOT NULL,

    execution_status VARCHAR(30) NOT NULL,

    records_read BIGINT DEFAULT 0,
    records_inserted BIGINT DEFAULT 0,
    records_skipped BIGINT DEFAULT 0,
    records_rejected BIGINT DEFAULT 0,

    started_at DATETIME(6)
        DEFAULT CURRENT_TIMESTAMP(6),

    completed_at DATETIME(6),

    error_message TEXT

);


-- ============================================================
-- 9. S3 FILE REGISTRY
-- PURPOSE: TRACK PROCESSED S3 FILES
-- FILE IDENTITY: SHA-256 HASH
-- ============================================================

CREATE TABLE IF NOT EXISTS etl_file_registry (

    file_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    bucket_name VARCHAR(255) NOT NULL,

    object_key VARCHAR(1024) NOT NULL,

    etag VARCHAR(255) NOT NULL,

    version_id VARCHAR(255),

    file_identity CHAR(64)
        CHARACTER SET ascii
        COLLATE ascii_bin NOT NULL,

    processing_status VARCHAR(30)
        DEFAULT 'PENDING',

    records_read BIGINT DEFAULT 0,
    records_inserted BIGINT DEFAULT 0,

    discovered_at DATETIME(6)
        DEFAULT CURRENT_TIMESTAMP(6),

    processed_at DATETIME(6),

    UNIQUE KEY uq_file_identity
        (file_identity)

);


-- ============================================================
-- END OF TARGET DATABASE SCHEMA
-- ============================================================
