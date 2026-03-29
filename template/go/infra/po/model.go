package po

import (
	"encoding/json"
	"time"

	"gorm.io/gorm"
)

const TimeFormat = "2006-01-02 15:04:05"

type LocalTime time.Time

func (t *LocalTime) UnmarshalJSON(data []byte) error {
	local, err := time.ParseInLocation(TimeFormat, string(data), time.Local)
	*t = LocalTime(local)
	return err
}

// 1. 给 JSON 序列化用（你要的接口）
func (t LocalTime) MarshalJSON() ([]byte, error) {
	return json.Marshal(t.String()) // 直接复用String()
}

// 2. 给 字符串转换、打印、fmt 用
func (t LocalTime) String() string {
	return time.Time(t).Format(TimeFormat)
}

// 🔥 最终完美版 BaseModel
type BaseModel struct {
	ID uint64 `gorm:"column:id;primaryKey;type:bigint;comment:主键ID"`
	// 👇 这里改成 timestamptz (PostgreSQL专用)
	CreatedAt LocalTime      `gorm:"column:created_at;type:timestamptz;not null;comment:创建时间"`
	UpdatedAt LocalTime      `gorm:"column:updated_at;type:timestamptz;comment:更新时间"`
	DeletedAt gorm.DeletedAt `gorm:"column:deleted_at;index;comment:软删除时间"`
}

// 自动创建表的
func AutoMigrate(db *gorm.DB) error {
	return db.AutoMigrate(
		&UserPO{},
	)
}
