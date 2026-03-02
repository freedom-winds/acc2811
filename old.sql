-- MySQL dump 10.13  Distrib 8.0.42, for Linux (x86_64)
--
-- Host: localhost    Database: c2811_accounting
-- ------------------------------------------------------
-- Server version	8.0.42-0ubuntu0.20.04.1

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `activities`
--

DROP TABLE IF EXISTS `activities`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `activities` (
  `id` int unsigned NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `remark` text,
  PRIMARY KEY (`id`),
  UNIQUE KEY `idx_activities_name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `activities`
--

LOCK TABLES `activities` WRITE;
/*!40000 ALTER TABLE `activities` DISABLE KEYS */;
INSERT INTO `activities` VALUES (1,'校园活动','学校组织的活动'),(2,'班级聚餐','班级一起吃饭'),(3,'其他','其他类型');
/*!40000 ALTER TABLE `activities` ENABLE KEYS */;
UNLOCK TABLES;



--
-- Table structure for table `expense_items`
--

DROP TABLE IF EXISTS `expense_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `expense_items` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `applicant_user_id` bigint unsigned NOT NULL,
  `apply_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `title` varchar(255) NOT NULL,
  `activity_id` int unsigned DEFAULT NULL,
  `amount` decimal(12,2) NOT NULL DEFAULT '0.00',
  `purchaser` varchar(255) NOT NULL,
  `purchase_time` datetime NOT NULL,
  `reason` text,
  `remark` text,
  `reimbursed` tinyint(1) NOT NULL DEFAULT '0',
  `reimbursed_at` datetime DEFAULT NULL,
  `status` enum('DRAFT','SUBMITTED','UNDER_REVIEW','APPROVED','REJECTED','REIMBURSED') NOT NULL DEFAULT 'DRAFT',
  `version` int unsigned NOT NULL DEFAULT '1',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_expense_purchase_time` (`purchase_time`),
  KEY `idx_expense_status` (`status`),
  KEY `idx_expense_activity` (`activity_id`),
  KEY `idx_expense_applicant` (`applicant_user_id`),
  CONSTRAINT `fk_expense_activity` FOREIGN KEY (`activity_id`) REFERENCES `activities` (`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_expense_user` FOREIGN KEY (`applicant_user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=18 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `expense_items`
--

LOCK TABLES `expense_items` WRITE;
/*!40000 ALTER TABLE `expense_items` DISABLE KEYS */;
INSERT INTO `expense_items` VALUES (2,7,'2025-09-07 01:00:05','快报+第一次板报',NULL,313.37,'武惜微','2025-08-26 16:00:00','快报+第一次板报','',1,'2025-09-07 08:52:16','REIMBURSED',10,'2025-09-07 01:00:05','2025-09-07 16:52:16'),(3,46,'2025-09-07 13:06:02','学生座位表',NULL,60.00,'李一诺','2025-08-30 16:00:00','','',0,NULL,'DRAFT',1,'2025-09-07 13:06:02','2025-09-07 13:06:02'),(4,1,'2025-09-13 13:24:56','9.10 教师节礼物',NULL,773.13,'周书群','2025-09-05 16:00:00','','',1,'2025-09-13 13:26:56','REIMBURSED',2,'2025-09-13 13:24:56','2025-09-13 21:26:56'),(5,1,'2025-09-30 12:23:05','9.29 集体生日蛋糕',NULL,410.40,'周书群','2025-09-28 16:00:00','','',1,'2025-09-30 14:48:22','REIMBURSED',3,'2025-09-30 12:23:05','2025-09-30 22:48:22'),(6,1,'2025-09-30 12:25:09','9.29 国庆联欢零食采购',NULL,920.81,'周书群','2025-09-26 16:00:00','','',1,'2025-09-30 14:48:22','REIMBURSED',3,'2025-09-30 12:25:09','2025-09-30 22:48:21'),(7,8,'2025-09-30 13:40:25','运动会入场式女生服装',NULL,745.00,'徐芝宸','2025-09-30 08:00:00','','',1,'2025-10-03 03:08:35','REIMBURSED',3,'2025-09-30 13:40:25','2025-10-03 11:08:34'),(8,1,'2025-09-30 14:48:13','学校英语报刊',NULL,300.00,'李一诺','2025-09-13 16:00:00','','',1,'2025-10-01 06:45:22','REIMBURSED',3,'2025-09-30 14:48:13','2025-10-01 14:45:22'),(9,8,'2025-10-06 07:30:29','入场式花球',NULL,96.00,'徐芝宸','2025-10-06 04:00:00','','',1,'2025-10-06 15:18:17','REIMBURSED',3,'2025-10-06 07:30:29','2025-10-06 23:18:17'),(10,1,'2025-11-08 11:02:08','11.7 集体生日蛋糕',NULL,409.90,'周书群','2025-11-06 16:00:00','','',1,'2025-11-08 11:03:44','REIMBURSED',2,'2025-11-08 11:02:08','2025-11-08 19:03:43'),(11,1,'2025-12-19 13:54:11','12.5 集体生日奶茶',NULL,583.30,'周书群','2025-12-05 04:00:00','','',1,'2025-12-19 14:01:37','REIMBURSED',4,'2025-12-19 13:54:11','2025-12-19 22:01:36'),(12,1,'2025-12-20 14:56:18','啦啦操花球',NULL,80.00,'符皓源','2025-09-29 04:00:00','','',1,'2025-12-20 14:57:41','REIMBURSED',4,'2025-12-20 14:56:18','2025-12-20 22:58:34'),(13,1,'2026-01-26 12:47:33','1.4 集体生日蛋糕',NULL,570.00,'周书群','2026-01-03 09:00:00','','',1,'2026-01-26 12:48:13','REIMBURSED',2,'2026-01-26 12:47:33','2026-01-26 20:48:12'),(14,1,'2026-01-26 12:50:10','12.25 狂欢夜商品购置（可乐&挂件）',NULL,654.00,'武惜微','2025-12-19 16:00:00','','',1,'2026-01-26 12:50:31','REIMBURSED',2,'2026-01-26 12:50:10','2026-01-26 20:50:30'),(15,1,'2026-01-26 12:51:58','艺术节特色创意服装',NULL,62.99,'张知予','2025-12-15 09:00:00','','',1,'2026-01-26 12:52:22','REIMBURSED',3,'2026-01-26 12:51:58','2026-01-26 20:52:21'),(16,1,'2026-01-26 13:17:05','12.25 狂欢夜商品购置（定制抱枕）',NULL,492.00,'何语瞳','2025-12-19 16:00:00','','',1,'2026-01-26 13:17:20','REIMBURSED',2,'2026-01-26 13:17:05','2026-01-26 21:17:20'),(17,1,'2026-01-29 01:56:52',' 12.25 狂欢夜商品购置（定制抱枕第2批）',NULL,147.00,'何语瞳','2025-12-27 01:56:22','','',1,'2026-01-29 01:57:26','REIMBURSED',2,'2026-01-29 01:56:52','2026-01-29 09:57:25');
/*!40000 ALTER TABLE `expense_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `files`
--

DROP TABLE IF EXISTS `files`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `files` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `owner_user_id` bigint unsigned NOT NULL,
  `item_type` enum('expense','income') NOT NULL,
  `item_id` bigint unsigned NOT NULL,
  `bucket` varchar(255) DEFAULT NULL,
  `storage` varchar(255) DEFAULT NULL,
  `path` varchar(1024) NOT NULL,
  `original_name` varchar(255) NOT NULL,
  `mime` varchar(100) NOT NULL,
  `size_bytes` bigint unsigned NOT NULL,
  `sha256` char(64) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_files_item` (`item_type`,`item_id`),
  KEY `idx_files_sha` (`sha256`),
  KEY `fk_files_user` (`owner_user_id`),
  CONSTRAINT `fk_files_user` FOREIGN KEY (`owner_user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=29 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `files`
--

LOCK TABLES `files` WRITE;
/*!40000 ALTER TABLE `files` DISABLE KEYS */;
INSERT INTO `files` VALUES (1,1,'expense',2,NULL,'local','expense/2/868d32483ade496386c273a80f42ecc6.jpg','微信图片_20250907085949_81_538.jpg','image/jpeg',198269,'96908b1626828f9845f26a976a130f6c38c6e07736abb611dbe9865c969c9f65','2025-09-07 12:54:57'),(2,1,'expense',2,NULL,'local','expense/2/555dd387de6945dda0b23f1670dfc765.jpg','微信图片_20250907085950_82_538.jpg','image/jpeg',100786,'31396c0d77696205ea73f569fabbffd799c5d91b8856a91b5b744bc013a4cc00','2025-09-07 12:58:56'),(3,1,'expense',2,NULL,'local','expense/2/07da1375916f4960943d9bee64b849a7.jpg','微信图片_20250907085951_83_538.jpg','image/jpeg',63168,'cba531a53db9f7d832db4e70584ffb557621e773f10c123d71aa54a76ce831f9','2025-09-07 12:59:03'),(4,1,'expense',2,NULL,'local','expense/2/f7e3c3c2ef0148e7a9c3f7d5b06ef122.jpg','微信图片_20250907085952_84_538.jpg','image/jpeg',80108,'6d426c46f7e69e5fbea9668945a08ea73557d988abb436b76f1a6508206f26f3','2025-09-07 12:59:03'),(5,1,'expense',4,NULL,'local','expense/4/b0fc2661cad94b208db05c00fce62001.png','910.png','image/png',1398654,'91552264687ab751a3fb26fc266934dd163152fb4aab2ebceba6bc88b73b020d','2025-09-13 21:26:25'),(6,1,'expense',4,NULL,'local','expense/4/55c46b1053d34727bea6a3175f50532e.png','9103.png','image/png',754892,'269e7bbcc86ba97392b2c800655564b4cddd00c8fa526dcd314c67b96a9a9642','2025-09-13 21:26:29'),(7,1,'expense',4,NULL,'local','expense/4/9dd8ebabae174a5684f121f99f6655dd.png','9102.png','image/png',1476006,'df201468ec9aed1cf599dc4ac5e2c895fef969a29c9182becca54c8969637fcd','2025-09-13 21:26:37'),(8,1,'expense',5,NULL,'local','expense/5/91bed9c1408c4fac91d690f0e7f0afe4.png','0929_1.png','image/png',624659,'b1874689cf9f00881e647ae4f13174a1c7a2cb574b40197b1a84c006cfe97ca6','2025-09-30 20:23:49'),(9,1,'expense',6,NULL,'local','expense/6/37d17acbd8324cdf9450cbae8b15eace.png','0929_4.png','image/png',1250651,'31110525159b0bb1caea380134f48432bac171e7aa5b48e5a001cbe12d974b0a','2025-09-30 21:32:21'),(10,1,'expense',6,NULL,'local','expense/6/5aa5301fff434425a2e26b2dd3ba22f2.png','0929_2.png','image/png',1742612,'9f5ba6121deed902ddf8c85159a9088b67280b2e787a7321dc1198bf2191f546','2025-09-30 21:32:22'),(11,1,'expense',6,NULL,'local','expense/6/826feacd47544da7b323cb3f5bced7f4.png','0929_3.png','image/png',1955815,'f229fd3692e3ddb1234e96aa853a3237f709d3b18b36cb865edee6111b78446a','2025-09-30 21:32:35'),(12,8,'expense',7,NULL,'local','expense/7/f64e357be67d4c68b177f4698b7a54e6.png','A2A44E74-F90C-454C-A249-3D9118EC4747.png','image/png',1558199,'24a15fae368cc842bd4bf3084e79b0f3d176147b45dba051124745b7ce02710d','2025-10-01 09:31:25'),(13,8,'expense',7,NULL,'local','expense/7/02473670219749cc96f075a566030ffc.png','C87F3EA3-D56B-42F0-B7F2-69E06FD75091.png','image/png',1390430,'f03332e1e2aa7646ea3648075bc211ee7dc8ab9c3a9842a5fe16cc7c97ecb1a1','2025-10-01 09:31:29'),(14,1,'expense',8,NULL,'local','expense/8/39e4dc1a07234151a7e0fa5360c70f68.png','0908.png','image/png',33793,'7e822a451d8f74b933787e4d7b0a002670af77ee75afa47ce8077e6e3c800fd7','2025-10-01 14:45:12'),(15,8,'expense',9,NULL,'local','expense/9/cdb585984d574d9cadba034f3153ecf3.jpg','0AC5382A-4DD8-415B-8BA1-79B3DBBB8E8F.jpeg','image/jpeg',579975,'c7b46e4d4c61d63db7ef7a8cbe0b7859e24c5538e9f9a543c36405f33c2681f2','2025-10-06 15:30:43'),(16,1,'expense',10,NULL,'local','expense/10/5ee5a5f2c4f142c7a2ef4c6a7b0e75d1.png','1108.png','image/png',810810,'4ac27cb6a8f2e5759d1b7f8459048cf9ec9a6263dbd9f6e7f268fd6f5db37135','2025-11-08 19:02:46'),(18,1,'expense',11,NULL,'local','expense/11/7b9ac4fc390549168b912274b1abfda6.jpg','12191.jpg','image/jpeg',255264,'005f3d4a064dbab233c3d89e3f4c37af13726d10f7e6f1d94b4be1da57d04276','2025-12-19 22:00:28'),(19,1,'expense',12,NULL,'local','expense/12/6282b8a1e59c4f4b9ac5bf3aebde3940.jpg','12202.jpg','image/jpeg',835394,'fdb704b2ae5a335119fd54f60b26efcf39f6b88fe9af7bf6628870f198680a6d','2025-12-20 22:56:43'),(22,1,'expense',12,NULL,'local','expense/12/88142bcb59e84857914e9f00ed601c38.jpg','12201.jpg','image/jpeg',6044912,'65d62d89d791bbfe18984559ac73dca7cc56c757467d5ab68de98fb900fec924','2025-12-20 22:58:20'),(23,1,'expense',13,NULL,'local','expense/13/80655eaad7b54394980016fdff3db15a.jpg','261.jpg','image/jpeg',215922,'3cd5c59b0fcee6b6f0b989ff56c1f701a0d3d9a37754249a872e001a3599ec3b','2026-01-26 20:48:07'),(24,1,'expense',14,NULL,'local','expense/14/f1495adce1e84beea40e6715cdee0863.jpg','262.jpg','image/jpeg',99631,'203e0f51441ea8d27ddb6e465ac7c3b6b20389d75adfc0e47ebccba676f476e2','2026-01-26 20:50:21'),(25,1,'expense',14,NULL,'local','expense/14/d34f72a247284d928b08622fbfdc902b.jpg','263.jpg','image/jpeg',130859,'a0693fd55b7c148e00d2b31aeded581cb0c2c25ce0f3d20b8187f1f789617c5e','2026-01-26 20:50:22'),(26,1,'expense',15,NULL,'local','expense/15/5abc731f4dd641729b9991bf95be5324.jpg','264.jpg','image/jpeg',994032,'45025f9aeb16b84e661a6a3fdee2b44ec5247b1a847851199d321cdae759b7e9','2026-01-26 20:52:16'),(27,1,'expense',16,NULL,'local','expense/16/f38c980c1d89419bb41fb73f2727847a.jpg','265.jpg','image/jpeg',210621,'17a3ead91a098c89efd75d825622bdde3c847a47ca65f89542190b8ba12358ea','2026-01-26 21:17:16'),(28,1,'expense',17,NULL,'local','expense/17/9cba760cafc841fca51839c35b51dcdf.jpg','266.jpg','image/jpeg',268875,'91e01bf1f6d812ffcec103e7404f5d9bbf7a3788db965403df46605e0d9f1e46','2026-01-29 09:57:21');
/*!40000 ALTER TABLE `files` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `income_items`
--

DROP TABLE IF EXISTS `income_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `income_items` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `start_time` datetime NOT NULL,
  `end_time` datetime NOT NULL,
  `people_count` int unsigned NOT NULL DEFAULT '0',
  `total_amount` decimal(12,2) NOT NULL DEFAULT '0.00',
  `per_capita` decimal(12,2) NOT NULL DEFAULT '0.00',
  `remark` text,
  `created_by_user_id` bigint unsigned NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_income_created_by` (`created_by_user_id`),
  KEY `idx_income_period` (`start_time`,`end_time`),
  CONSTRAINT `fk_income_user` FOREIGN KEY (`created_by_user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `income_items`
--

LOCK TABLES `income_items` WRITE;
/*!40000 ALTER TABLE `income_items` DISABLE KEYS */;
INSERT INTO `income_items` VALUES (1,'9月第一次班费','2025-08-29 16:00:00','2025-08-29 16:00:00',45,9000.00,200.00,'',1,'2025-08-31 01:25:18','2025-09-13 21:27:22'),(2,'12.25 狂欢夜收入','2025-12-25 14:00:00','2025-12-25 15:00:00',1,505.00,505.00,'',1,'2026-01-26 12:55:23','2026-01-26 21:09:31');
/*!40000 ALTER TABLE `income_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `student_no` varchar(64) NOT NULL,
  `role` enum('A','B','C') NOT NULL DEFAULT 'A',
  `password_hash` varchar(255) NOT NULL,
  `first_login_at` datetime DEFAULT NULL,
  `last_login_at` datetime DEFAULT NULL,
  `first_login_ip` varchar(45) DEFAULT NULL,
  `last_login_ip` varchar(45) DEFAULT NULL,
  `has_changed_initial_password` tinyint(1) NOT NULL DEFAULT '0',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `student_no` (`student_no`),
  KEY `idx_users_student_no` (`student_no`)
) ENGINE=InnoDB AUTO_INCREMENT=48 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'281199','C','$argon2id$v=19$m=65536,t=3,p=4$54YfoJ+jFa1rQLMXXijjKQ$tZ89Soep7rc1AoW0IGiaUtY4f+tPnFMpKSyYz1FPpqc','2025-08-31 01:20:37','2026-03-01 17:20:44','127.0.0.1','117.175.142.4',1,'2025-08-30 23:44:39','2026-03-01 17:20:44'),(2,'281101','A','$argon2id$v=19$m=65536,t=3,p=4$+vlJwwHU+M7riQdPVuR9pw$Tu6AjQPCA/m1KYKoQrjLITYlleIfimVo1I4NbIStmcQ','2025-09-06 00:42:36','2025-09-06 00:42:36','117.135.92.225','117.135.92.225',0,'2025-08-30 23:50:12','2025-09-06 00:42:36'),(3,'281102','A','$argon2id$v=19$m=65536,t=3,p=4$tAHJEwccbVuTHlJuz2BRkA$pD6C8FabvHVwD4+d+NhYVETFsBo4pFqkPPk/fhLemeQ','2025-08-31 01:29:03','2025-08-31 01:29:03','127.0.0.1','127.0.0.1',1,'2025-08-30 23:53:24','2025-08-31 01:29:18'),(4,'281103','A','$argon2id$v=19$m=65536,t=3,p=4$udnlf0iYuriTV81P7PLCbQ$VnnwKE4Qo1irlzU9gPvvQxSr1UK5N1y5CoSZD4LCZbQ',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:24','2025-08-30 23:53:24'),(5,'281104','A','$argon2id$v=19$m=65536,t=3,p=4$DPktDwi2FGRWIT7aBe7UJA$PtPKxQjTAEeqPjDcPcbzmXRfowhSpvInR7EiZmf4/6A','2025-10-10 00:50:09','2025-10-10 00:50:09','101.230.134.133','101.230.134.133',0,'2025-08-30 23:53:24','2025-10-10 00:50:09'),(6,'281105','B','$argon2id$v=19$m=65536,t=3,p=4$ofLmZh4FR/Z26ViVNxTNww$tFaKq79/6obAxWjM34SSr5+dYEv9yB6+3EjLovL86ug',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:24','2025-09-06 14:08:11'),(7,'281106','B','$argon2id$v=19$m=65536,t=3,p=4$GZ0yPLP4W3mOG9Jxe0xBqA$lPO1rf+tLhnVkL7WZtHLtbUk07vdNm3M/ZMRbTJ8GHM','2025-09-05 12:36:18','2025-09-06 09:20:19','127.0.0.1','114.86.52.194',1,'2025-08-30 23:53:25','2025-09-07 00:56:46'),(8,'281107','B','$argon2id$v=19$m=65536,t=3,p=4$XQVbMQOJmQySnsZqYi7eJg$P0bfyDNqsberOqTjsNRSs7mzJyGKu4pGoATkjbWjcIo','2025-09-30 12:23:53','2025-10-06 07:29:58','114.86.64.152','114.86.64.152',1,'2025-08-30 23:53:25','2025-10-06 07:29:58'),(9,'281108','A','$argon2id$v=19$m=65536,t=3,p=4$oC6wcswbWmqqKtOsqFTNqA$T9T0n2GDdgBRey97I0aPvkWVRkTEtguZUpcAkyqcCc0','2025-09-07 04:28:48','2025-09-07 04:28:48','101.90.134.44','101.90.134.44',0,'2025-08-30 23:53:25','2025-09-07 04:28:48'),(10,'281151','A','$argon2id$v=19$m=65536,t=3,p=4$4C63cBaD7okohynSyoB0vg$42pI+7qDTGmTlOnpWsdmfwkP/sAu3tFePgCacmJiYvE',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:25','2025-08-30 23:53:25'),(11,'281152','A','$argon2id$v=19$m=65536,t=3,p=4$ZrtZrKB5NYbS8RMJ+bQsnw$K/v8kRUWMSMReFH6arh/V7/v50x1sRPDU5s0IFPpW5Y','2025-08-31 01:50:06','2025-09-21 09:28:44','127.0.0.1','117.143.18.222',1,'2025-08-30 23:53:25','2025-09-21 09:28:44'),(12,'281153','A','$argon2id$v=19$m=65536,t=3,p=4$kzcPBpA2uGhN2/KxoPwCmQ$NRuYQAlk6fpFiKqsPDw9Bw4AoYKyFrRq7N+1RDtoAew','2025-08-31 11:30:14','2025-08-31 11:30:14','127.0.0.1','127.0.0.1',1,'2025-08-30 23:53:25','2025-08-31 11:31:43'),(13,'281154','A','$argon2id$v=19$m=65536,t=3,p=4$VoM+MBnq1n5zL4JhocMKIw$Qk9x/sJ4yQrFalMC96v5qLrrd8KD8yMR6ZO2/hbSMpQ',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:26','2025-08-30 23:53:26'),(14,'281155','A','$argon2id$v=19$m=65536,t=3,p=4$GIwodcMiuz3SktFa5kUrJw$cJEr/PzmRWuNgDMKs1Y/GBCroM0jGocVt8ed7/JG+qw',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:26','2025-08-30 23:53:26'),(15,'281156','A','$argon2id$v=19$m=65536,t=3,p=4$1ZTPDDi+nWtBxZso4Y22Fg$tMss3t3eDshw7SiATKmA1E78lFz4R0pJfxdOf/SBdRg',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:26','2025-08-30 23:53:26'),(16,'281157','A','$argon2id$v=19$m=65536,t=3,p=4$cfS/3q43lvPyatmsSbFv/A$5JGJ3bmGoumFYOz3PoyzvtvGuM/Pl9tyLKY9C6Padus',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:26','2025-08-30 23:53:26'),(17,'281158','A','$argon2id$v=19$m=65536,t=3,p=4$P5zavhXlG61v6lJuSLw5WA$y5pN7d9b549/QkQ0waNYhPOjhwmPZoNVTXHXOF5r2dQ',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:26','2025-08-30 23:53:26'),(18,'281159','A','$argon2id$v=19$m=65536,t=3,p=4$Ag9lhmuwMQfVhhHPPI3LMw$LtP4GekoywWUbqBKD03Vb6rMENHE38+BKqsiZsKtffA',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:26','2025-08-30 23:53:26'),(19,'281160','A','$argon2id$v=19$m=65536,t=3,p=4$OLN/mFtosdRp1GOpc8hIWQ$M9xAhQtxbySK05reDtRYydAR2mgOz6FT9ubPoDaQlqY',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:27','2025-08-30 23:53:27'),(20,'281161','A','$argon2id$v=19$m=65536,t=3,p=4$2T9MIo5ew7CVQNepyiuHWw$8+1rTGuGoiXKy2eUDLgryp7ZZnnL/3H7GmnrWldE4Sw',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:27','2025-08-30 23:53:27'),(21,'281162','A','$argon2id$v=19$m=65536,t=3,p=4$pbkOgLRNFZoa2RsWBoPo6Q$skiElQuLPzJ4I/g3gkjBKwVZ87jbv74UgxlCNiZkOVk',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:27','2025-08-30 23:53:27'),(22,'281163','A','$argon2id$v=19$m=65536,t=3,p=4$6bvlFhq4fXpgtm49dp6O9A$Pg8dlACh8/rZ9mYQIxXpkMGNvuyHJ4ji1oSclphZyEM','2025-08-31 13:18:03','2025-08-31 13:18:03','127.0.0.1','127.0.0.1',0,'2025-08-30 23:53:27','2025-08-31 13:18:03'),(23,'281164','A','$argon2id$v=19$m=65536,t=3,p=4$dvXWYQFVGD5EMn566IMNnw$vCLzmQH94qRv4MIyigSg4XzWhRpS7al7b6e7ox98lHA',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:27','2025-08-30 23:53:27'),(24,'281165','A','$argon2id$v=19$m=65536,t=3,p=4$WwmBkKyDM19K1JfAuxHBNQ$l9LDT53tf7r8bYsHMYJwqzmB0l3E+UskWIMlebxs5Mo',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:27','2025-08-30 23:53:27'),(25,'281166','A','$argon2id$v=19$m=65536,t=3,p=4$VckcZVKrPaLwP0ItaKWQJw$/rD4hMfqlkvTGUcvfu3dWSObCpxZy8XUG67PhCMGPvI','2025-08-31 02:32:21','2025-08-31 02:32:21','127.0.0.1','127.0.0.1',0,'2025-08-30 23:53:28','2025-08-31 02:32:21'),(26,'281167','A','$argon2id$v=19$m=65536,t=3,p=4$/ZiMRwpgeVy49uXQesOqYA$SJLksq1BjGBRS0qcifds/AHukmryrATn/UKSM3WZWzU','2025-09-05 11:03:30','2025-09-05 11:03:30','127.0.0.1','127.0.0.1',1,'2025-08-30 23:53:28','2025-09-05 11:04:28'),(27,'281168','A','$argon2id$v=19$m=65536,t=3,p=4$bZce1GxDtDmDfqnj1z1o4A$x0+L1+Tx0WiswNFcX6vbuyXVY9qYFhIIaTbq3+ZowYQ',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:28','2025-08-30 23:53:28'),(28,'281169','A','$argon2id$v=19$m=65536,t=3,p=4$sbwmnWLPmKfGoauyvJRVwQ$oZAk2tXdHuf6aYYD6yinwmNk7LYvMo//UTmAis5LhJ8',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:28','2025-08-30 23:53:28'),(29,'281170','A','$argon2id$v=19$m=65536,t=3,p=4$RA8FK8AtFo78ZDYmzENcww$dMNC56AzyhcYm/cMpAMKpYU9zgLyfVeyoJS1mAegLeA',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:28','2025-08-30 23:53:28'),(30,'281171','A','$argon2id$v=19$m=65536,t=3,p=4$nkVLJLGI7rA6LN85ap0g8A$knS7MnQ6BYAhAXNYgnXPCKvjnAIVaFOWjTe1OWDRBBI','2025-09-05 11:03:06','2025-09-06 09:54:27','127.0.0.1','101.87.150.135',0,'2025-08-30 23:53:28','2025-09-06 09:54:27'),(31,'281172','A','$argon2id$v=19$m=65536,t=3,p=4$GDy4fGaFAruIQgUocGgmWg$PK7lbREiV0zjn02QW3DGV6OfRqtX1gSOxPUmKJLYWf4','2025-08-31 01:44:27','2025-09-06 00:43:51','127.0.0.1','117.135.92.225',1,'2025-08-30 23:53:29','2025-09-06 00:43:51'),(32,'281173','A','$argon2id$v=19$m=65536,t=3,p=4$pu9Dvj4HFEH23A1bmMpAnw$oVyJIZrVbRknIIZOK0qhnLBrwZuuhEc97VrGBX1PcuI',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:29','2025-08-30 23:53:29'),(33,'281174','A','$argon2id$v=19$m=65536,t=3,p=4$oXV++kzFfCRqGvhq67BMKA$DGn8+lquOxAqXj+OEag5bgw1ptiTaoqatoynRTamy64','2025-08-31 01:47:42','2025-08-31 01:47:42','127.0.0.1','127.0.0.1',1,'2025-08-30 23:53:29','2025-08-31 01:49:05'),(34,'281175','A','$argon2id$v=19$m=65536,t=3,p=4$3Dg5eR2eCaqqnIojdqbNAQ$JaZFJxnf9x3sj4odHqB7aXQ16PMGj5N9EwtnGefmay4',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:29','2025-08-30 23:53:29'),(35,'281176','B','$argon2id$v=19$m=65536,t=3,p=4$XvsEaOTNZBUXymgQTS8o3g$Fb6/AWjGChm7JQPcrRE6vIJm21BxDbXJCT4EDgd6460','2025-08-31 01:30:23','2025-09-06 09:17:08','127.0.0.1','58.38.121.178',0,'2025-08-30 23:53:29','2025-09-06 17:24:06'),(36,'281177','A','$argon2id$v=19$m=65536,t=3,p=4$/5h964N0LzBqHfoenFKUGg$Ikh6u8Rd5lzD26xWA2nlUn590hud8W+ffCwB0VqwGJw',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:29','2025-08-30 23:53:29'),(37,'281178','A','$argon2id$v=19$m=65536,t=3,p=4$3ktFZGppwIKedEaXRqjVTQ$GAVXeqfHpWimf1cmpd7ji3tZ3PEGvA7OkRV0NghtLqI',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:30','2025-08-30 23:53:30'),(38,'281179','A','$argon2id$v=19$m=65536,t=3,p=4$Y8AyNZ+t2gupgNZmIFr/8g$qDaw5aiboxmL2oLrEXyOVzYVrWmYly96iBDxCXxNhT4',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:30','2025-08-30 23:53:30'),(39,'281180','A','$argon2id$v=19$m=65536,t=3,p=4$ty3YRmGq5JTKbu8Gm/tJwQ$mhXFsZk5xDczXk6H+lqVjbyNBQX6YCU29NGXf32ljBc','2025-08-31 01:57:31','2025-09-06 09:08:43','127.0.0.1','117.185.150.237',1,'2025-08-30 23:53:30','2025-09-06 09:09:41'),(40,'281181','A','$argon2id$v=19$m=65536,t=3,p=4$AhYVYcWrWfxkClK2ZscLSQ$FqvWJfOERWyKJixhhwtKNZNzMk1j+PPQeABbxf8RP8w',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:30','2025-08-30 23:53:30'),(41,'281182','A','$argon2id$v=19$m=65536,t=3,p=4$colALAG1rBGLjO2QsdpnRQ$uPLiXPyTdkzLWvOjbhkQt81kl3nrLMz7EXPfCbs0HBo','2025-08-31 01:36:22','2025-09-06 08:04:26','127.0.0.1','139.226.12.56',1,'2025-08-30 23:53:30','2025-09-06 08:04:26'),(42,'281183','A','$argon2id$v=19$m=65536,t=3,p=4$GNH63KsVmZhxJM1fewArxQ$/6i7JEURhbengNRSjWGVfsG6FoOb2UwJwUm0wzUNORI',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:30','2025-08-30 23:53:30'),(43,'281185','A','$argon2id$v=19$m=65536,t=3,p=4$/mzZMEXOpP488Y0cFIPWxQ$rMun14vURaJ2E4jrhrgRYnd5Dy/QvZuZfqwYjeE/cUQ',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:31','2025-08-30 23:53:31'),(44,'281186','A','$argon2id$v=19$m=65536,t=3,p=4$R7B/1A6KRuYHaiVor+W+NQ$vMo54ULg6liKyIRQWPrqQvtRutKA6PgAwb5HfniH0Es',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:31','2025-08-30 23:53:31'),(45,'281187','A','$argon2id$v=19$m=65536,t=3,p=4$g/6l0KT0shM8Kpjo/m27nA$8lXHuwQmTnk1ffpBOFzj0RRWhiYA8013So8vMhzDSoU',NULL,NULL,NULL,NULL,0,'2025-08-30 23:53:31','2025-08-30 23:53:31'),(46,'281100','B','$argon2id$v=19$m=65536,t=3,p=4$n9Z0ISgjB6e6Cn7FRc7RGw$TZJMRPmXFGyrMqYV0FABHjUvjsv+/oLXKebQRpeahGQ','2025-09-01 13:23:19','2026-01-28 05:10:39','127.0.0.1','122.144.194.186',1,'2025-08-30 23:53:31','2026-01-28 05:10:39'),(47,'280000','C','$argon2id$v=19$m=65536,t=3,p=4$ItSGge8S4mOPepfPgWg9EQ$6CLjspGVsqn1/4usKi4yDu/0szM8tDrploux+MtPrCk','2026-02-27 08:44:55','2026-02-27 08:45:17','142.249.36.220','117.175.142.4',1,'2026-02-27 16:44:39','2026-02-27 08:45:17');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-03-02  1:26:18
