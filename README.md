# 中银理财产品浏览页

列出中银理财官网的全部个人产品，可以搜索、筛选，点星号加入关注清单。关注清单保存在私有仓库 `boc-quota-monitor` 的 `products.yaml`，定时监测按它推送。

- 产品数据：`.github/workflows/update.yml` 每天 3 次从官网公开接口抓取，写入 `products_all.json`。
- 这个仓库是公开的，里面只有公开的产品数据，没有任何密钥。
- 网页保存关注清单用的是你自己在网页“设置”里填的 GitHub token，只存在你这台设备的浏览器里。
