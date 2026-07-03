# AI Pet Agent M0

Windows 桌面智能体养成软件 M0 MVP。当前版本根据 `开发方案.md`、`Windows桌面智能体养成软件PRD.md` 和 `项目UI原型图全景.png` 实现核心验证闭环：

- 桌面无边框透明蛋/宠物窗口
- 点击唤出蓝色像素风透明聊天气泡
- Mock AI 文本对话
- 有效对话轮次统计，6轮触发孵化（等价于 PRD 的“超过5轮”）
- 基于对话关键词生成画像标签
- 孵化后切换为 `cats/walk` 像素猫动画
- 主动聊天频控开关
- 设置中心、画像删除、本地埋点日志
- 托盘菜单入口

## 运行

```powershell
conda activate anygen
python -m pip install -r requirements.txt
python main.py
```

也可以直接运行已打包的 M0 可执行文件：

```powershell
& '.\dist\AI Pet Agent.exe'
```

## 测试

```powershell
conda activate anygen
python -m unittest discover -s tests
```

## 打包

```powershell
conda activate anygen
$env:PYTHONNOUSERSITE='1'
python -m PyInstaller packaging/ai_pet_agent.spec --noconfirm --clean
```

M0 阶段使用本地 Mock AI，不需要网络和账号。运行数据默认保存到 `.local_data/`。
