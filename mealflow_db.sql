-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 07, 2026 at 12:24 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.0.30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `mealflow_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `categories`
--

CREATE TABLE `categories` (
  `category_id` int(11) NOT NULL,
  `category_name` varchar(100) NOT NULL,
  `description` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `categories`
--

INSERT INTO `categories` (`category_id`, `category_name`, `description`) VALUES
(1, 'Meat & Poultry', 'Meat, chicken, and poultry ingredients'),
(2, 'Vegetables', 'Fresh and frozen vegetables'),
(3, 'Dairy', 'Milk, cheese, butter, and other dairy products'),
(4, 'Seasonings', 'Spices, herbs, and flavoring ingredients');

-- --------------------------------------------------------

--
-- Table structure for table `ingredients`
--

CREATE TABLE `ingredients` (
  `ingredient_id` int(11) NOT NULL,
  `category_id` int(11) NOT NULL,
  `ingredient_name` varchar(150) NOT NULL,
  `unit` varchar(30) NOT NULL,
  `reorder_level` decimal(10,2) NOT NULL DEFAULT 0.00
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `ingredients`
--

INSERT INTO `ingredients` (`ingredient_id`, `category_id`, `ingredient_name`, `unit`, `reorder_level`) VALUES
(1, 1, 'Chicken Breast', 'kg', 15.00),
(2, 2, 'Carrots', 'kg', 5.00),
(3, 3, 'Cheddar Cheese', 'kg', 3.00);

-- --------------------------------------------------------

--
-- Table structure for table `packaging_materials`
--

CREATE TABLE `packaging_materials` (
  `packaging_id` int(11) NOT NULL,
  `material_name` varchar(150) NOT NULL,
  `unit` varchar(30) NOT NULL,
  `quantity_on_hand` decimal(10,2) NOT NULL DEFAULT 0.00,
  `reorder_level` decimal(10,2) NOT NULL DEFAULT 0.00
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `packaging_materials`
--

INSERT INTO `packaging_materials` (`packaging_id`, `material_name`, `unit`, `quantity_on_hand`, `reorder_level`) VALUES
(1, 'Meal Prep Container', 'pcs', 90.00, 25.00);

-- --------------------------------------------------------

--
-- Table structure for table `production_batches`
--

CREATE TABLE `production_batches` (
  `batch_id` int(11) NOT NULL,
  `recipe_id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `planned_quantity` int(11) NOT NULL,
  `produced_quantity` int(11) NOT NULL DEFAULT 0,
  `production_date` datetime NOT NULL DEFAULT current_timestamp(),
  `status` enum('Planned','In Progress','Completed','Cancelled') NOT NULL DEFAULT 'Planned'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `production_batches`
--

INSERT INTO `production_batches` (`batch_id`, `recipe_id`, `user_id`, `planned_quantity`, `produced_quantity`, `production_date`, `status`) VALUES
(1, 1, 2, 20, 15, '2026-12-07 18:35:57', 'In Progress');

-- --------------------------------------------------------

--
-- Table structure for table `production_consumption`
--

CREATE TABLE `production_consumption` (
  `consumption_id` int(11) NOT NULL,
  `batch_id` int(11) NOT NULL,
  `purchase_item_id` int(11) NOT NULL,
  `quantity_used` decimal(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `production_consumption`
--

INSERT INTO `production_consumption` (`consumption_id`, `batch_id`, `purchase_item_id`, `quantity_used`) VALUES
(1, 1, 2, 0.40);

-- --------------------------------------------------------

--
-- Table structure for table `production_packaging`
--

CREATE TABLE `production_packaging` (
  `production_packaging_id` int(11) NOT NULL,
  `batch_id` int(11) NOT NULL,
  `packaging_id` int(11) NOT NULL,
  `quantity_used` decimal(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `production_packaging`
--

INSERT INTO `production_packaging` (`production_packaging_id`, `batch_id`, `packaging_id`, `quantity_used`) VALUES
(1, 1, 1, 15.00),
(2, 1, 1, 15.00);

-- --------------------------------------------------------

--
-- Table structure for table `purchases`
--

CREATE TABLE `purchases` (
  `purchase_id` int(11) NOT NULL,
  `supplier_id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `purchase_date` date NOT NULL DEFAULT curdate(),
  `status` enum('Pending','Received','Cancelled') NOT NULL DEFAULT 'Pending'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `purchases`
--

INSERT INTO `purchases` (`purchase_id`, `supplier_id`, `user_id`, `purchase_date`, `status`) VALUES
(1, 1, 2, '0000-00-00', 'Received');

-- --------------------------------------------------------

--
-- Table structure for table `purchase_items`
--

CREATE TABLE `purchase_items` (
  `purchase_item_id` int(11) NOT NULL,
  `purchase_id` int(11) NOT NULL,
  `ingredient_id` int(11) NOT NULL,
  `lot_code` varchar(100) DEFAULT NULL,
  `quantity_received` decimal(10,2) NOT NULL,
  `quantity_remaining` decimal(10,2) NOT NULL,
  `unit_cost` decimal(10,2) NOT NULL,
  `expiration_date` date DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `purchase_items`
--

INSERT INTO `purchase_items` (`purchase_item_id`, `purchase_id`, `ingredient_id`, `lot_code`, `quantity_received`, `quantity_remaining`, `unit_cost`, `expiration_date`) VALUES
(2, 1, 1, 'CHICKEN-LOT-001', 20.00, 19.60, 250.00, '2026-12-20'),
(3, 1, 2, 'CARROT-TEST-001', 5.00, 5.00, 80.00, '2026-12-25');

-- --------------------------------------------------------

--
-- Table structure for table `recipes`
--

CREATE TABLE `recipes` (
  `recipe_id` int(11) NOT NULL,
  `recipe_name` varchar(150) NOT NULL,
  `description` text DEFAULT NULL,
  `serving_size` int(11) NOT NULL DEFAULT 1,
  `status` enum('Active','Inactive') NOT NULL DEFAULT 'Active'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `recipes`
--

INSERT INTO `recipes` (`recipe_id`, `recipe_name`, `description`, `serving_size`, `status`) VALUES
(1, 'Creamy Cheesy Chicken Bowl', 'Creamy cheddar chicken breast bowl served with fresh carrots and prepared for meal production.', 2, 'Active');

-- --------------------------------------------------------

--
-- Table structure for table `recipe_ingredients`
--

CREATE TABLE `recipe_ingredients` (
  `recipe_ingredient_id` int(11) NOT NULL,
  `recipe_id` int(11) NOT NULL,
  `ingredient_id` int(11) NOT NULL,
  `quantity_required` decimal(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `recipe_ingredients`
--

INSERT INTO `recipe_ingredients` (`recipe_ingredient_id`, `recipe_id`, `ingredient_id`, `quantity_required`) VALUES
(1, 1, 1, 0.40),
(2, 1, 2, 0.20),
(3, 1, 3, 0.10);

-- --------------------------------------------------------

--
-- Table structure for table `suppliers`
--

CREATE TABLE `suppliers` (
  `supplier_id` int(11) NOT NULL,
  `supplier_name` varchar(150) NOT NULL,
  `contact_person` varchar(100) DEFAULT NULL,
  `phone` varchar(30) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `address` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `suppliers`
--

INSERT INTO `suppliers` (`supplier_id`, `supplier_name`, `contact_person`, `phone`, `email`, `address`) VALUES
(1, 'Magnolia Supplies', 'Jeje Monca', '09674208008', 'Magnolia@example.com', 'Babuyan, Philippines');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `user_id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `full_name` varchar(100) NOT NULL,
  `role` enum('Admin','Staff') NOT NULL DEFAULT 'Staff'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`user_id`, `username`, `password_hash`, `full_name`, `role`) VALUES
(1, 'dajisbored', '$2b$12$sutsZcuUq9jkx.9ebvfWN.wLoavzWnS734rp/Mc1IkMJxzmhIW3qm', 'Herrold Arenas', 'Staff'),
(2, 'adminmanager', '$2b$12$4aJSrGXyWcihFnSPefbhhe7GrlTvZXUymoRB1Fag9Z6E2yfl5us8i', 'MealFlow Administrator', 'Admin'),
(3, 'viceadmin', '$2b$12$J1z79VQPpOcFiYUOIuEQJurxH2SqoDnoM3ZfZ1kYZBKWi94.5aWUS', 'Vice Administrator', 'Admin');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `categories`
--
ALTER TABLE `categories`
  ADD PRIMARY KEY (`category_id`),
  ADD UNIQUE KEY `category_name` (`category_name`);

--
-- Indexes for table `ingredients`
--
ALTER TABLE `ingredients`
  ADD PRIMARY KEY (`ingredient_id`),
  ADD KEY `fk_ingredients_category` (`category_id`);

--
-- Indexes for table `packaging_materials`
--
ALTER TABLE `packaging_materials`
  ADD PRIMARY KEY (`packaging_id`);

--
-- Indexes for table `production_batches`
--
ALTER TABLE `production_batches`
  ADD PRIMARY KEY (`batch_id`),
  ADD KEY `fk_production_batches_recipe` (`recipe_id`),
  ADD KEY `fk_production_batches_user` (`user_id`);

--
-- Indexes for table `production_consumption`
--
ALTER TABLE `production_consumption`
  ADD PRIMARY KEY (`consumption_id`),
  ADD KEY `fk_production_consumption_batch` (`batch_id`),
  ADD KEY `fk_production_consumption_purchase_item` (`purchase_item_id`);

--
-- Indexes for table `production_packaging`
--
ALTER TABLE `production_packaging`
  ADD PRIMARY KEY (`production_packaging_id`),
  ADD KEY `fk_production_packaging_batch` (`batch_id`),
  ADD KEY `fk_production_packaging_material` (`packaging_id`);

--
-- Indexes for table `purchases`
--
ALTER TABLE `purchases`
  ADD PRIMARY KEY (`purchase_id`),
  ADD KEY `fk_purchases_supplier` (`supplier_id`),
  ADD KEY `fk_purchases_user` (`user_id`);

--
-- Indexes for table `purchase_items`
--
ALTER TABLE `purchase_items`
  ADD PRIMARY KEY (`purchase_item_id`),
  ADD KEY `fk_purchase_items_purchase` (`purchase_id`),
  ADD KEY `fk_purchase_items_ingredient` (`ingredient_id`);

--
-- Indexes for table `recipes`
--
ALTER TABLE `recipes`
  ADD PRIMARY KEY (`recipe_id`);

--
-- Indexes for table `recipe_ingredients`
--
ALTER TABLE `recipe_ingredients`
  ADD PRIMARY KEY (`recipe_ingredient_id`),
  ADD UNIQUE KEY `uq_recipe_ingredient` (`recipe_id`,`ingredient_id`),
  ADD KEY `fk_recipe_ingredients_ingredient` (`ingredient_id`);

--
-- Indexes for table `suppliers`
--
ALTER TABLE `suppliers`
  ADD PRIMARY KEY (`supplier_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`user_id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `categories`
--
ALTER TABLE `categories`
  MODIFY `category_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `ingredients`
--
ALTER TABLE `ingredients`
  MODIFY `ingredient_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `packaging_materials`
--
ALTER TABLE `packaging_materials`
  MODIFY `packaging_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `production_batches`
--
ALTER TABLE `production_batches`
  MODIFY `batch_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `production_consumption`
--
ALTER TABLE `production_consumption`
  MODIFY `consumption_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `production_packaging`
--
ALTER TABLE `production_packaging`
  MODIFY `production_packaging_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `purchases`
--
ALTER TABLE `purchases`
  MODIFY `purchase_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `purchase_items`
--
ALTER TABLE `purchase_items`
  MODIFY `purchase_item_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `recipes`
--
ALTER TABLE `recipes`
  MODIFY `recipe_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `recipe_ingredients`
--
ALTER TABLE `recipe_ingredients`
  MODIFY `recipe_ingredient_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `suppliers`
--
ALTER TABLE `suppliers`
  MODIFY `supplier_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `user_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `ingredients`
--
ALTER TABLE `ingredients`
  ADD CONSTRAINT `fk_ingredients_category` FOREIGN KEY (`category_id`) REFERENCES `categories` (`category_id`) ON UPDATE CASCADE;

--
-- Constraints for table `production_batches`
--
ALTER TABLE `production_batches`
  ADD CONSTRAINT `fk_production_batches_recipe` FOREIGN KEY (`recipe_id`) REFERENCES `recipes` (`recipe_id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_production_batches_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON UPDATE CASCADE;

--
-- Constraints for table `production_consumption`
--
ALTER TABLE `production_consumption`
  ADD CONSTRAINT `fk_production_consumption_batch` FOREIGN KEY (`batch_id`) REFERENCES `production_batches` (`batch_id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_production_consumption_purchase_item` FOREIGN KEY (`purchase_item_id`) REFERENCES `purchase_items` (`purchase_item_id`) ON UPDATE CASCADE;

--
-- Constraints for table `production_packaging`
--
ALTER TABLE `production_packaging`
  ADD CONSTRAINT `fk_production_packaging_batch` FOREIGN KEY (`batch_id`) REFERENCES `production_batches` (`batch_id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_production_packaging_material` FOREIGN KEY (`packaging_id`) REFERENCES `packaging_materials` (`packaging_id`) ON UPDATE CASCADE;

--
-- Constraints for table `purchases`
--
ALTER TABLE `purchases`
  ADD CONSTRAINT `fk_purchases_supplier` FOREIGN KEY (`supplier_id`) REFERENCES `suppliers` (`supplier_id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_purchases_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON UPDATE CASCADE;

--
-- Constraints for table `purchase_items`
--
ALTER TABLE `purchase_items`
  ADD CONSTRAINT `fk_purchase_items_ingredient` FOREIGN KEY (`ingredient_id`) REFERENCES `ingredients` (`ingredient_id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_purchase_items_purchase` FOREIGN KEY (`purchase_id`) REFERENCES `purchases` (`purchase_id`) ON UPDATE CASCADE;

--
-- Constraints for table `recipe_ingredients`
--
ALTER TABLE `recipe_ingredients`
  ADD CONSTRAINT `fk_recipe_ingredients_ingredient` FOREIGN KEY (`ingredient_id`) REFERENCES `ingredients` (`ingredient_id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_recipe_ingredients_recipe` FOREIGN KEY (`recipe_id`) REFERENCES `recipes` (`recipe_id`) ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
