
IF DB_ID('retail_source_db') IS NULL
BEGIN
    CREATE DATABASE retail_source_db;
END;
GO

USE retail_source_db;
GO

CREATE TABLE inventory (
    inventory_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    product_id BIGINT NOT NULL,
    warehouse_id INT NOT NULL,
    available_quantity INT NOT NULL,
    reserved_quantity INT NOT NULL DEFAULT 0,
    inventory_status VARCHAR(30) NOT NULL,
    created_at DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

CREATE INDEX idx_inventory_created
ON inventory(created_at, inventory_id);
GO
