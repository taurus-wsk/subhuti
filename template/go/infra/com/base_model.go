package data

import (
	"time"

	"gorm.io/gorm"
)

// BaseModel 保持不变，GORM 模型定义与数据库类型无关
type BaseModel struct {
	Id        uint64         `gorm:"primary_key" json:"id,omitempty"`
	CreatedAt time.Time      `gorm:"created_at; <-:create" json:"created_at,omitempty"`
	UpdatedAt time.Time      `gorm:"updated_at" json:"updated_at,omitempty"`
	DeletedAt gorm.DeletedAt `gorm:"deleted_at" json:"deleted_at,omitempty"`
}

func (b *BaseModel) SetId(id uint64) {
	b.Id = id
}

func (b *BaseModel) GetId() uint64 {
	return b.Id
}
