-- ============================================================
-- 闻天下新闻（toutiao）数据库表结构
-- 数据库：MySQL 8.0+ / 库名: news_app / 字符集: utf8mb4
-- 说明：仅包含表结构，不含任何业务数据
-- 来源：根据 backend/models/ 下的 SQLAlchemy ORM 模型生成（2026-11-28）
-- 用法：mysql -u root -p < db/schema.sql
-- ============================================================

SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS `news_app`
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE `news_app`;

-- 按外键依赖倒序删除，便于重复导入
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS `history`;
DROP TABLE IF EXISTS `favorite`;
DROP TABLE IF EXISTS `news`;
DROP TABLE IF EXISTS `news_category`;
DROP TABLE IF EXISTS `user_token`;
DROP TABLE IF EXISTS `user`;
SET FOREIGN_KEY_CHECKS = 1;

-- 用户信息表
CREATE TABLE user (
	id INTEGER NOT NULL COMMENT '用户ID' AUTO_INCREMENT, 
	username VARCHAR(50) NOT NULL COMMENT '用户名', 
	password VARCHAR(255) NOT NULL COMMENT '密码（加密存储）', 
	nickname VARCHAR(50) COMMENT '昵称', 
	avatar VARCHAR(255) COMMENT '头像URL' DEFAULT 'https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg', 
	gender ENUM('male','female','unknown') COMMENT '性别' DEFAULT 'unknown', 
	bio VARCHAR(500) COMMENT '个人简介' DEFAULT '这个人很懒，什么都没留下', 
	phone VARCHAR(20) COMMENT '手机号', 
	created_at DATETIME NOT NULL COMMENT '创建时间' DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME NOT NULL COMMENT '更新时间' DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, 
	PRIMARY KEY (id), 
	UNIQUE (username), 
	UNIQUE (phone)
)ENGINE=InnoDB CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE INDEX `phone_UNIQUE` ON user (phone);

CREATE INDEX `username_UNIQUE` ON user (username);

-- 用户登录令牌表
CREATE TABLE user_token (
	id INTEGER NOT NULL COMMENT '令牌ID' AUTO_INCREMENT, 
	user_id INTEGER NOT NULL COMMENT '用户ID', 
	token VARCHAR(255) NOT NULL COMMENT '令牌值', 
	expires_at DATETIME NOT NULL COMMENT '过期时间', 
	created_at DATETIME NOT NULL COMMENT '创建时间' DEFAULT CURRENT_TIMESTAMP, 
	PRIMARY KEY (id), 
	UNIQUE (token), 
	FOREIGN KEY(user_id) REFERENCES user (id)
)ENGINE=InnoDB CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE INDEX fk_user_token_user_idx ON user_token (user_id);

CREATE INDEX `token_UNIQUE` ON user_token (token);

-- 新闻分类表
CREATE TABLE news_category (
	id INTEGER NOT NULL COMMENT '分类id' AUTO_INCREMENT, 
	name VARCHAR(50) NOT NULL COMMENT '分类名称', 
	sort_order INTEGER NOT NULL COMMENT '排序' DEFAULT 0, 
	created_at DATETIME NOT NULL COMMENT '创建时间' DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME NOT NULL COMMENT '更新时间' DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, 
	PRIMARY KEY (id), 
	UNIQUE (name)
)ENGINE=InnoDB CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 新闻表
CREATE TABLE news (
	id INTEGER NOT NULL COMMENT '新闻ID' AUTO_INCREMENT, 
	title VARCHAR(255) NOT NULL COMMENT '新闻标题', 
	description VARCHAR(500) COMMENT '新闻简介', 
	content TEXT NOT NULL COMMENT '新闻内容', 
	image VARCHAR(255) COMMENT '封面图片URL', 
	author VARCHAR(50) COMMENT '作者', 
	category_id INTEGER NOT NULL COMMENT '分类ID', 
	views INTEGER NOT NULL COMMENT '浏览量' DEFAULT 0, 
	publish_time DATETIME NOT NULL COMMENT '发布时间' DEFAULT CURRENT_TIMESTAMP, 
	created_at DATETIME NOT NULL COMMENT '创建时间' DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME NOT NULL COMMENT '更新时间' DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, 
	PRIMARY KEY (id), 
	FOREIGN KEY(category_id) REFERENCES news_category (id)
)ENGINE=InnoDB CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE INDEX fk_news_category_idx ON news (category_id);

CREATE INDEX idx_publish_time ON news (publish_time);

-- 收藏表（同一用户对同一新闻只能收藏一次）
CREATE TABLE favorite (
	id INTEGER NOT NULL COMMENT '收藏ID' AUTO_INCREMENT, 
	user_id INTEGER NOT NULL COMMENT '用户ID', 
	news_id INTEGER NOT NULL COMMENT '新闻ID', 
	created_at DATETIME NOT NULL COMMENT '收藏时间' DEFAULT CURRENT_TIMESTAMP, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES user (id), 
	FOREIGN KEY(news_id) REFERENCES news (id), 
	CONSTRAINT user_news_unique UNIQUE (user_id, news_id)
)ENGINE=InnoDB CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE INDEX fk_favorite_news_idx ON favorite (news_id);

CREATE INDEX fk_favorite_user_idx ON favorite (user_id);

-- 浏览历史表
CREATE TABLE history (
	id INTEGER NOT NULL COMMENT '历史ID' AUTO_INCREMENT, 
	user_id INTEGER NOT NULL COMMENT '用户ID', 
	news_id INTEGER NOT NULL COMMENT '新闻ID', 
	view_time DATETIME NOT NULL COMMENT '浏览时间' DEFAULT CURRENT_TIMESTAMP, 
	PRIMARY KEY (id), 
	FOREIGN KEY(news_id) REFERENCES news (id), 
	FOREIGN KEY(user_id) REFERENCES user (id)
)ENGINE=InnoDB CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE INDEX fk_history_news_idx ON history (news_id);

CREATE INDEX fk_history_user_idx ON history (user_id);

CREATE INDEX idx_view_time ON history (view_time);
