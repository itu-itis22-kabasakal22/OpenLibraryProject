CREATE DATABASE openlibrary_db;
USE openlibrary_db;

CREATE TABLE Categories(

    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255)

);

DESCRIBE Categories;

INSERT INTO Categories(category_name, description)
VALUES('Psychology','Books about human behaviour');

INSERT INTO Categories(category_name,description)
VALUES('Neuroscience','Books about the brain'),
('Computer Science','Books about computing'),
('History','Books about historical events');

UPDATE Categories
SET description = 'Psychology and human behaviour books'
WHERE category_id=1;

INSERT INTO Categories(category_name)
VALUE('test_category');
DELETE FROM Categories
WHERE category_name='test_category';
SELECT * FROM Categories;

