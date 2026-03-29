-- 优化后的 RAG 专用向量表
CREATE TABLE IF NOT EXISTS document_vectors (
    id SERIAL PRIMARY KEY,                -- 自增主键
    content TEXT NOT NULL,                -- 原始文本内容（RAG 上下文核心）
    embedding vector(1536) NOT NULL,      -- 1536维向量（适配主流 Embedding 模型）
    created_at TIMESTAMP DEFAULT NOW(),   -- 创建时间
    -- 👇 新增 RAG 必备字段
    document_id VARCHAR(64) NOT NULL,     -- 关联原始文档ID（比如PDF/文档的唯一标识，方便溯源）
    document_name VARCHAR(255),           -- 文档名称（比如“产品手册.pdf”）
    chunk_id VARCHAR(64) NOT NULL,        -- 文本分片ID（RAG 通常把长文档拆分成小分片，标识分片）
    chunk_index INT,                      -- 分片序号（还原长文档的上下文顺序）
    source VARCHAR(64) NOT NULL,          -- 文档来源（比如“官网”“知识库”“PDF”，方便筛选）
    metadata JSONB                        -- 自定义元数据（比如作者、权限、分类，灵活扩展）
);

-- 新增索引（提升 RAG 检索效率）
CREATE INDEX idx_embedding_cosine ON document_vectors USING ivfflat (embedding vector_cosine_ops); -- 向量余弦索引
CREATE INDEX idx_document_id ON document_vectors (document_id); -- 文档ID索引（批量删除/筛选）
CREATE INDEX idx_source ON document_vectors (source); -- 来源索引（按来源检索）