-- 创建枚举类型（自定义类型）
CREATE TYPE user_status AS ENUM ('active', 'inactive', 'banned');

-- 创建复合类型（可包含多个字段的类型）
CREATE TYPE address AS (
    street varchar(255),
    city varchar(100),
    zip_code varchar(20),
    country varchar(100)
);

-- 创建示例表，包含多种数据类型
CREATE TABLE example_types (
    -- 整数类型
    id serial PRIMARY KEY, -- 自增整数（int4）
    big_id bigint NOT NULL, -- 大整数（8字节）
    small_count smallint DEFAULT 0, -- 小整数（2字节）
    
    -- 浮点类型
    price numeric(10, 2) NOT NULL, -- 精确小数（总位数10，小数位2）
    average_score double precision, -- 双精度浮点数
    ratio real, -- 单精度浮点数
    
    -- 字符类型
    username varchar(50) NOT NULL UNIQUE, -- 可变长度字符串
    fixed_code char(8) NOT NULL, -- 固定长度字符串（不足补空格）
    description text, -- 长文本（无长度限制）
    
    -- 日期时间类型
    created_at timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP, -- 带时区的时间戳
    birth_date date, -- 日期（无时间）
    event_time time, -- 时间（无日期）
    duration interval, -- 时间间隔
    
    -- 布尔与枚举
    is_verified boolean DEFAULT false, -- 布尔值
    status user_status DEFAULT 'active', -- 枚举类型（引用上面定义的user_status）
    
    -- 复合类型（引用上面定义的address）
    home_address address,
    
    -- 数组类型
    tags text[], -- 文本数组
    scores integer[], -- 整数数组
    
    -- 二进制与特殊类型
    avatar bytea, -- 二进制数据
    unique_token uuid DEFAULT gen_random_uuid(), -- UUID（需pg13+，自动生成唯一标识）
    
    -- JSON类型
    extra_info jsonb -- JSONB（二进制存储，支持索引和高效查询）
);

-- 插入示例数据
INSERT INTO example_types (
    big_id, price, username, fixed_code, 
    birth_date, status, tags, extra_info
) VALUES (
    1234567890123, 99.99, 'johndoe', 'ABC12345',
    '1990-05-15', 'active', 
    ARRAY['postgres', 'database', 'example'], -- 数组赋值
    '{"hobby": "reading", "preferences": {"theme": "dark"}}'::jsonb -- JSONB赋值
);
