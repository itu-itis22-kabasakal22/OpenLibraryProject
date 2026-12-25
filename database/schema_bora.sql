-- Owner: Bora Bayram (820220318)
-- Canonical schema for the Publishers and Editions module.
--
-- Run order on a fresh database:
--   1. Categories schema
--   2. Books schema (Books.book_id must be VARCHAR(32))
--   3. This file
--
-- Existing older tables are not altered by CREATE TABLE IF NOT EXISTS.
-- For an existing database, review and run migrate_publishers_editions.sql.

CREATE DATABASE IF NOT EXISTS openlibrary_db;
USE openlibrary_db;

CREATE TABLE IF NOT EXISTS publishers (
    publisher_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    country VARCHAR(100) NULL,
    city VARCHAR(100) NULL,
    website VARCHAR(500) NULL,
    description TEXT NULL,
    founded_year SMALLINT UNSIGNED NULL,
    PRIMARY KEY (publisher_id),
    CONSTRAINT uq_publishers_name UNIQUE (name)
);

CREATE TABLE IF NOT EXISTS editions (
    edition_id VARCHAR(32) NOT NULL,
    book_id VARCHAR(32) NOT NULL,
    publisher_id INT UNSIGNED NULL,
    title VARCHAR(500) NOT NULL,
    publish_year SMALLINT UNSIGNED NULL,
    isbn VARCHAR(20) NULL,
    page_count INT UNSIGNED NULL,
    language VARCHAR(50) NULL,
    format VARCHAR(100) NULL,
    PRIMARY KEY (edition_id),
    INDEX idx_editions_book_id (book_id),
    INDEX idx_editions_publisher_id (publisher_id),
    CONSTRAINT fk_editions_book
        FOREIGN KEY (book_id)
        REFERENCES Books (book_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_editions_publisher
        FOREIGN KEY (publisher_id)
        REFERENCES publishers (publisher_id)
        ON UPDATE CASCADE
        ON DELETE SET NULL
);
