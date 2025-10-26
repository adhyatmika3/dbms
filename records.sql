use vehicle_rental;

DESCRIBE reservations;
DROP TABLE IF EXISTS reservations;
CREATE TABLE reservations (
    reservation_id INT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    vehicle_type VARCHAR(50) NOT NULL,
    pickup_date DATE NOT NULL,
    return_date DATE NOT NULL,
    contact_number VARCHAR(15) NOT NULL,
    duration INT,
    estimated_cost INT,
    status VARCHAR(20),
    timestamp DATETIME
);
select * from reservations;

DROP TABLE IF EXISTS reservations;
CREATE TABLE reservations (
    reservation_id INT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    vehicle_type VARCHAR(50) NOT NULL,
    pickup_date DATE NOT NULL,
    return_date DATE NOT NULL,
    contact_number VARCHAR(15) NOT NULL,
    duration INT,
    estimated_cost INT,
    status VARCHAR(20),
    timestamp DATETIME
);



CREATE USER 'pythonuser'@'localhost' IDENTIFIED BY 'pythonpw123';
GRANT ALL PRIVILEGES ON vehicle_rental.* TO 'pythonuser'@'localhost';
FLUSH PRIVILEGES;

ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '12345';
FLUSH PRIVILEGES;






