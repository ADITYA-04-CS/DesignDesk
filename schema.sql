CREATE TABLE IF NOT EXISTS inquiries (
    id VARCHAR(12) PRIMARY KEY,
    client_id INT NOT NULL,
    designer_id INT NOT NULL,
    name VARCHAR(255) NOT NULL,
    type VARCHAR(100) NOT NULL,
    location VARCHAR(255) NOT NULL,
    budget VARCHAR(50),
    timeline VARCHAR(50),
    vision TEXT,
    status ENUM('Pending','Approved','Declined') DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES users(id),
    FOREIGN KEY (designer_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS projects (
    id VARCHAR(12) PRIMARY KEY,
    client_id INT NOT NULL,
    designer_id INT NOT NULL,
    name VARCHAR(255) NOT NULL,
    location VARCHAR(255),
    budget DECIMAL(15,2) DEFAULT 0,
    progress INT DEFAULT 0,
    status ENUM('In Progress','Completed','On Hold') DEFAULT 'In Progress',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES users(id),
    FOREIGN KEY (designer_id) REFERENCES users(id)
);
