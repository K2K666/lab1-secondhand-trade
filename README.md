# 实验四：环校集市质量验证

康子凯 / 241240048。基于实验三的 Python 标准库、SQLite、原生浏览器项目。

运行：`cd code` 后执行 `python -m campus_trade serve`，访问 http://127.0.0.1:8765/ 。
创建首个超级管理员：`python -m campus_trade create-super --phone 13800000000`，按提示输入密码。
验证码仅用于本机演示。

验证（从仓库根目录）：
```
python -m pip install -r requirements-dev.txt
cd code
python -m coverage run --branch --source=campus_trade -m unittest discover -s tests -v
python -m coverage report
python build.py
cd ..
python tools/fuzz_inputs.py --output fuzz-fixed.json
python -m bandit -r code/campus_trade -f json
python -m ruff check code/campus_trade --select E,F,I --ignore E501
```

修复：通用文本拒绝孤立代理码点；密码保留空格语义并单独验证 UTF-8 可编码性；HTTP URL 解析失败返回 400。
`.github/workflows/ci.yml` 在所有分支 push、PR 和手动运行时执行完整测试、覆盖率和模糊回归。
原始代码及主动植入缺陷放在提交包的 analyze/ 中供复现，不加入运行时。
