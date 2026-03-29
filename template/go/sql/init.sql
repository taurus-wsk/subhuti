CREATE TABLE articles (
  id bigserial NOT NULL,  -- PostgreSQL 中使用 bigserial 实现自增 bigint
  title varchar(255) NOT NULL,
  content text NOT NULL,
  published_at timestamp NOT NULL,  -- PostgreSQL 中 datetime 对应 timestamp
  score real NULL,  -- PostgreSQL 中 DOUBLE 对应 double precision
  author_id bigint NOT NULL,
  tag_name varchar(255) DEFAULT NULL,
  created_at timestamp DEFAULT NULL,
  updated_at timestamp DEFAULT NULL,
  deleted_at timestamp DEFAULT NULL,
  PRIMARY KEY (id)
);
 


CREATE TABLE users (
  id bigint NOT NULL,  -- 若需要自增可改为 bigserial
  username varchar(50) NOT NULL,
  email varchar(50) NOT NULL,
  password varchar(255) NOT NULL,
  created_at timestamp NOT NULL,
  updated_at timestamp DEFAULT NULL,
  deleted_at timestamp DEFAULT NULL,
  PRIMARY KEY (id)
);