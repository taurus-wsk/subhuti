package elog

import (
	"context"
	"fmt"
	"os"
	"sync"
	"time"

	"go.uber.org/zap"
	"go.uber.org/zap/zapcore"
	"gopkg.in/natefinch/lumberjack.v2"
)

// 全局单例 + 懒加载（自动初始化）
var (
	GlobalLogger *zap.Logger
	once         sync.Once
)

// 上下文 key
type ctxKey int

const (
	RequestIDKey ctxKey = iota
	UserIdKey
)

// 🔥 懒加载自动初始化（你不用手动调用了）
func ensureInit() {
	once.Do(func() {
		// 默认自动初始化（dev 模式、输出控制台）
		_ = InitLogger(nil)
	})
}

// ==================== 自动带 trace_id 的日志 ====================
func CtxDebug(ctx context.Context, msg string, fields ...zap.Field) {
	ensureInit()
	GlobalLogger.Debug(msg, appendTraceID(ctx, fields...)...)
}

func CtxInfo(ctx context.Context, msg string, fields ...zap.Field) {
	ensureInit()
	GlobalLogger.Info(msg, appendTraceID(ctx, fields...)...)
}

func CtxWarn(ctx context.Context, msg string, fields ...zap.Field) {
	ensureInit()
	GlobalLogger.Warn(msg, appendTraceID(ctx, fields...)...)
}

func CtxError(ctx context.Context, msg string, fields ...zap.Field) {
	ensureInit()
	GlobalLogger.Error(msg, appendTraceID(ctx, fields...)...)
}

// ==================== 普通全局日志 ====================
func Debug(msg string, fields ...zap.Field) {
	ensureInit()
	GlobalLogger.Debug(msg, fields...)
}

func Info(msg string, fields ...zap.Field) {
	ensureInit()
	GlobalLogger.Info(msg, fields...)
}

func Warn(msg string, fields ...zap.Field) {
	ensureInit()
	GlobalLogger.Warn(msg, fields...)
}

func Error(msg string, fields ...zap.Field) {
	ensureInit()
	GlobalLogger.Error(msg, fields...)
}

// ==================== 工具 ====================
func GenerateRequestID() string {
	return fmt.Sprintf("%x", time.Now().UnixNano())
}

func GetIdFromContext(ctx context.Context, id ctxKey) string {
	if rid, ok := ctx.Value(id).(string); ok {
		return rid
	}
	return ""
}
func WithRequestIDKey(ctx context.Context, reqID string) context.Context {
	return context.WithValue(ctx, RequestIDKey, reqID)
}
func WithUserId(ctx context.Context, id string) context.Context {
	ctx = context.WithValue(ctx, UserIdKey, id)
	return ctx
}

func appendTraceID(ctx context.Context, fields ...zap.Field) []zap.Field {
	if rid := GetIdFromContext(ctx, RequestIDKey); rid != "" {
		fields = append(fields, zap.String("trace_id", rid))
	}
	return fields
}

// ==================== 下面是原来的初始化逻辑（你不用管） ====================
type Config struct {
	Level         string
	Mode          string
	FilePath      string
	MaxSize       int
	MaxBackups    int
	MaxAge        int
	Compress      bool
	ShowLine      bool
	StacktraceKey string
}

var defaultConfig = Config{
	Level:         "debug",
	Mode:          "dev",
	FilePath:      "",
	MaxSize:       100,
	MaxBackups:    7,
	MaxAge:        30,
	Compress:      true,
	ShowLine:      true,
	StacktraceKey: "stack",
}

func InitLogger(cfg *Config) error {
	if cfg == nil {
		cfg = &defaultConfig
	}

	level := zapcore.DebugLevel
	switch cfg.Level {
	case "info":
		level = zapcore.InfoLevel
	case "warn":
		level = zapcore.WarnLevel
	case "error":
		level = zapcore.ErrorLevel
	}

	encConfig := zapcore.EncoderConfig{
		TimeKey:       "time",
		LevelKey:      "level",
		CallerKey:     "caller",
		MessageKey:    "msg",
		StacktraceKey: cfg.StacktraceKey,
		EncodeLevel:   zapcore.LowercaseLevelEncoder,
		EncodeTime: func(t time.Time, enc zapcore.PrimitiveArrayEncoder) {
			enc.AppendString(t.Format("2006-01-02 15:04:05.000"))
		},
		EncodeCaller: zapcore.ShortCallerEncoder,
	}

	var encoder zapcore.Encoder
	if cfg.Mode == "dev" {
		encoder = zapcore.NewConsoleEncoder(encConfig)
	} else {
		encoder = zapcore.NewJSONEncoder(encConfig)
	}

	var ws zapcore.WriteSyncer
	if cfg.FilePath != "" {
		ws = zapcore.AddSync(&lumberjack.Logger{
			Filename:   cfg.FilePath,
			MaxSize:    cfg.MaxSize,
			MaxBackups: cfg.MaxBackups,
			MaxAge:     cfg.MaxAge,
			Compress:   cfg.Compress,
		})
	} else {
		ws = zapcore.AddSync(os.Stdout)
	}

	core := zapcore.NewCore(encoder, ws, level)
	opts := []zap.Option{zap.AddStacktrace(zapcore.ErrorLevel)}
	if cfg.ShowLine {
		opts = append(opts, zap.AddCaller())
	}

	GlobalLogger = zap.New(core, opts...)
	zap.ReplaceGlobals(GlobalLogger)
	return nil
}
