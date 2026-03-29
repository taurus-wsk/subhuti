package base

import (
	"context"
	"{{ProjectName}}/domain/base/aggregate"
)

type IBaseRepo interface {
	Register(ctx context.Context, user *aggregate.Base) error
	FindByEmail(ctx context.Context, email string) (*aggregate.Base, error)
	FindByUserId(ctx context.Context, userId string) (*aggregate.Base, error)
	UpdateUsername(ctx context.Context, user *aggregate.Base) error
	ChangePassword(ctx context.Context, data *aggregate.Base) error
}
