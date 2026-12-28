# dora-code

[Dora Code](https://github.com/xenoblues/dora-code) is [Fira Code](https://github.com/tonsky/FiraCode) with rounded corners, rounded Chinese and Japanese characters exactly two cells wide, and [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) icons. This package holds the font files, a command that installs them, and Matplotlib support.

圆角等宽字体 [Dora Code](https://github.com/xenoblues/dora-code)：圆角 Fira Code + 圆角汉字 + Nerd Fonts 图标。本包含字体文件、安装命令和 Matplotlib 支持。

![Dora Code](https://raw.githubusercontent.com/xenoblues/dora-code/main/images/preview.png)

## Install the font / 安装字体

```bash
pip install dora-code
dora-code install
```

`pip` only downloads the files; the second command installs them for the current user, without administrator rights. Restart your terminal or editor afterwards. `dora-code uninstall` removes them; run it before `pip uninstall`.

`pip` 只下载文件，第二条命令才把字体装给当前用户，不需要管理员权限。装好后请重启终端或编辑器。卸载用 `dora-code uninstall`，请在 `pip uninstall` 之前运行。

On Windows some programs only see fonts installed for all users. If the font is missing there, install it from [GitHub Releases](https://github.com/xenoblues/dora-code/releases) instead.

Windows 上有些软件只识别“为所有用户安装”的字体，找不到时请改从 [GitHub Releases](https://github.com/xenoblues/dora-code/releases) 安装。

## Matplotlib

Chinese and Japanese text shows correctly, without installing the font on the system / 无需装进系统，图中的中文和日文即可正常显示：

```python
import dora_code
import matplotlib.pyplot as plt

dora_code.use_in_matplotlib()
plt.title("圆角代码字体")
```

## Pillow and others / Pillow 等

```python
import dora_code
from PIL import ImageFont

font = ImageFont.truetype(dora_code.path("Retina", italic=True), 32)
```

Weights / 字重：`Regular` 400, `Retina` 450, `Medium` 500, `Bold` 700, each with an italic / 都有斜体。

The NF (larger icons) and EN (without CJK) families are on [GitHub Releases](https://github.com/xenoblues/dora-code/releases); for web pages, use the [npm package](https://www.npmjs.com/package/dora-code).

## License / 许可

[SIL Open Font License 1.1](https://github.com/xenoblues/dora-code/blob/main/OFL.txt). Sources and copyrights / 来源与版权：[NOTICES.md](https://github.com/xenoblues/dora-code/blob/main/NOTICES.md).
