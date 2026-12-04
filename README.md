# 中银理财产品浏览页

列出中银理财官网的全部个人产品，可以搜索、筛选，点星号加入关注清单。关注清单保存在私有仓库 `boc-quota-monitor` 的 `products.yaml`，定时监测按它推送。

- 产品数据：`.github/workflows/update.yml` 每天 3 次从官网公开接口抓取，写入 `products_all.json`。
- 这个仓库是公开的，里面只有公开的产品数据，没有任何密钥。
- 每个人用自己的用户名和口令登录，通过 Cloudflare 小服务保存自己的清单（部署方法见 boc-quota-monitor 的 README），服务地址填在 `config.js`。
