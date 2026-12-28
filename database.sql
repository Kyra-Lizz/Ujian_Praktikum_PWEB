CREATE DATABASE IF NOT EXISTS db_keuangan CHARACTER SET utf8mb4;
USE db_keuangan;

CREATE TABLE IF NOT EXISTS kategori (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nama VARCHAR(50) NOT NULL UNIQUE,
  jenis ENUM('pemasukan','pengeluaran') NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS transaksi (
  id INT AUTO_INCREMENT PRIMARY KEY,
  tanggal DATE NOT NULL,
  kategori_id INT NOT NULL,
  jumlah DECIMAL(15,0) NOT NULL,
  keterangan VARCHAR(255) NOT NULL DEFAULT '',
  FOREIGN KEY (kategori_id) REFERENCES kategori(id) ON DELETE RESTRICT
) ENGINE=InnoDB;

INSERT IGNORE INTO kategori (nama, jenis) VALUES
('Gaji','pemasukan'), ('Uang Saku','pemasukan'), ('Bonus','pemasukan'),
('Makanan','pengeluaran'), ('Transportasi','pengeluaran'),
('Pendidikan','pengeluaran'), ('Hiburan','pengeluaran');
