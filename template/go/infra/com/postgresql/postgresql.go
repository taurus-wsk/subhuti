package postgresql

import (
	"{{ProjectName}}/infra/pkg/di"
	"{{ProjectName}}/infra/po"

	"gorm.io/driver/postgres"
	"gorm.io/gorm"
	"gorm.io/gorm/logger"
)

type DB struct {
	db *gorm.DB
}

func NewPostgres() *DB {
	return &DB{
		db: nil,
	}
}

// 🔥 内部自己拿配置，自己创建
func (m *DB) Start(cfg di.IConfig) error {
	dbCfg := cfg.GetDBConfig()

	// PostgreSQL DSN 格式: "host=localhost port=5432 user=postgres password=secret dbname=test sslmode=disable"
	// dsn := "host=" + m.Path +
	// 	" port=" + m.Port + // 需要确保配置中有端口字段
	// 	" user=" + m.Username +
	// 	" password=" + m.Password +
	// 	" dbname=" + m.DbName +
	// 	" " + m.Config // 额外配置如 sslmode=disable
	// PostgreSQL 配置
	pgConfig := postgres.Config{
		DSN:                  dbCfg.DSN,
		PreferSimpleProtocol: true, // 是否使用简单协议
	}

	db, err := gorm.Open(postgres.New(pgConfig), gormConfig())
	if err != nil {
		return err
	}

	m.db = db
	err = po.AutoMigrate(db)
    if err != nil {
        panic("自动创建表失败: " + err.Error())
    }
	return nil
}

func (m *DB) Stop() error {
	sql, _ := m.db.DB()
	return sql.Close()
}

func (m *DB) GetDB() interface{} {
	return m.db
}

// // GormPostgres 创建 PostgreSQL 数据库连接
// func GormPostgres(m *data.SqlConfig) (*gorm.DB, error) {
// 	// 这里假设 data.SqlConfig 结构体兼容 PostgreSQL 配置
// 	// 实际项目中可能需要创建专门的 Postgres 配置结构体
// 	if m.DbName == "" {
// 		return nil, errors.New("数据库名不能为空")
// 	}

// 	// PostgreSQL DSN 格式: "host=localhost port=5432 user=postgres password=secret dbname=test sslmode=disable"
// 	dsn := "host=" + m.Path +
// 		" port=" + m.Port + // 需要确保配置中有端口字段
// 		" user=" + m.Username +
// 		" password=" + m.Password +
// 		" dbname=" + m.DbName +
// 		" " + m.Config // 额外配置如 sslmode=disable

// 	// PostgreSQL 配置
// 	pgConfig := postgres.Config{
// 		DSN:                  dsn,
// 		PreferSimpleProtocol: true, // 是否使用简单协议
// 	}

// 	if db, err := gorm.Open(postgres.New(pgConfig), gormConfig()); err != nil {
// 		return nil, err
// 	} else {
// 		sqlDB, _ := db.DB()
// 		sqlDB.SetMaxIdleConns(m.MaxIdleConns)
// 		sqlDB.SetMaxOpenConns(m.MaxOpenConns)
// 		sqlDB.SetConnMaxLifetime(time.Minute * 3)
// 		return db, nil
// 	}
// }

// // DBClose 关闭数据库连接
// func DBClose(db *gorm.DB) {
// 	sqlDB, err := db.DB()
// 	if err != nil {
// 		// 实际项目中建议使用日志记录错误
// 		return
// 	}
// 	sqlDB.Close()
// }

// gormConfig 配置 GORM 日志及其他参数
func gormConfig() *gorm.Config {
	return &gorm.Config{
		Logger:                                   logger.Default.LogMode(logger.Info),
		DisableForeignKeyConstraintWhenMigrating: true,
	}
}
