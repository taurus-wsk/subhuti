package repo

import (
	"context"

	"{{ProjectName}}/domain/base/aggregate"
	"{{ProjectName}}/infra/pkg/converter"
	"{{ProjectName}}/infra/pkg/di"
	"{{ProjectName}}/infra/po"
	"errors"

	"gorm.io/gorm"
)

type BaseRepo struct {
	Db *gorm.DB
	*di.BaseComponentNode
}

var BaseRepoData *BaseRepo

func (b *BaseRepo) Build(c *di.Container) any {
	db := c.DB().GetDB().(*gorm.DB)

	return &BaseRepo{
		Db: db,
	}
}

func NewBaseRepo() *BaseRepo {
	BaseRepoData = &BaseRepo{
		BaseComponentNode: di.NewBaseComponentNode(di.NodeInfrastructure),
	}
	return BaseRepoData
}

// 注册
func (b *BaseRepo) Register(ctx context.Context, u *aggregate.Base) error {
	p := converter.Domain2DTO[aggregate.Base, po.UserPO](u)
	result := b.Db.Create(p) // 不用 Table()，自动识别
	return result.Error
}

// 根据邮箱查询（修复版）
func (b *BaseRepo) FindByEmail(ctx context.Context, email string) (*aggregate.Base, error) {
	var userPO po.UserPO

	// 1. 查询 PO
	err := b.Db.Where("email = ?", email).First(&userPO).Error
	if err == gorm.ErrRecordNotFound {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}

	// 2. PO 转 领域模型
	user := converter.DTO2Domain[po.UserPO, aggregate.Base](&userPO)
	return user, nil
}
func (b *BaseRepo) FindByUserId(ctx context.Context, uid string) (*aggregate.Base, error) {
	var userPO po.UserPO

	// 1. 查询 PO
	err := b.Db.Where("user_id = ?", uid).First(&userPO).Error
	if err == gorm.ErrRecordNotFound {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}

	// 2. PO 转 领域模型
	user := converter.DTO2Domain[po.UserPO, aggregate.Base](&userPO)
	return user, nil
}
func (b *BaseRepo) UpdateUsername(ctx context.Context, u *aggregate.Base) error {
	err := b.Db.WithContext(ctx).
		Model(&po.UserPO{}).
		Where("user_id = ?", u.UserId).
		Update("user_name", u.UserName).
		Error

	return err
}

// 修改密码（修复版）
func (b *BaseRepo) ChangePassword(ctx context.Context, data *aggregate.Base) error {
	var userPO po.UserPO

	// 1. 先查PO
	err := b.Db.Where("email = ?", data.Email).First(&userPO).Error
	if err != nil {
		return err
	}

	// 2. 更新
	result := b.Db.Model(&userPO).Update("password", data.Password)
	if result.RowsAffected == 0 {
		return errors.New("用户不存在")
	}
	return result.Error
}
