-- Shop database
CREATE TABLE categories (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name VARCHAR(80) NOT NULL,
  description TEXT
);
CREATE TABLE products (
  id INT PRIMARY KEY AUTO_INCREMENT,
  title VARCHAR(120) NOT NULL,
  price DECIMAL(10,2) NOT NULL,
  in_stock BOOLEAN DEFAULT 1,
  category_id INT,
  status ENUM('draft','live','archived') DEFAULT 'draft',
  created DATE,
  FOREIGN KEY (category_id) REFERENCES categories(id)
);
INSERT INTO categories (id, name, description) VALUES (1,'Phones','Mobile devices'),(2,'Laptops','Notebooks, ultrabooks');
INSERT INTO products (id, title, price, in_stock, category_id, status, created) VALUES (1,'Pixel 9',799.00,1,1,'live','2026-01-10'),(2,'ThinkBook',1299.5,0,2,'draft','2026-02-02');
