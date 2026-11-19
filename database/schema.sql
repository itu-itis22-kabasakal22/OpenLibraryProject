USE openlibrary_db;

CREATE TABLE Categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255)
);

CREATE TABLE BookCategories (
    book_id VARCHAR(32),
    category_id INT,

    PRIMARY KEY (book_id, category_id),

    FOREIGN KEY (category_id)
    REFERENCES Categories(category_id)
);