
CREATE DATABASE openlibrary_db;
USE openlibrary_db;

CREATE TABLE Publishers (
    publisher_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    country VARCHAR(100),
    city VARCHAR(100),
    website VARCHAR(500),
    description TEXT,
    founded_year SMALLINT UNSIGNED
);
INSERT INTO Publishers
(name, country, city, website, description, founded_year)
VALUES
('Penguin Random House', 'USA', 'New York',
 'https://www.penguinrandomhouse.com',
 'International publishing company', 1927),

('HarperCollins', 'USA', 'New York',
 'https://www.harpercollins.com',
 'International book publisher', 1989),

('Can Yayinlari', 'Turkey', 'Istanbul',
 'https://www.canyayinlari.com',
 'Turkish publishing house', 1981);

SHOW TABLES;

DESCRIBE Publishers;

SELECT * FROM Publishers;