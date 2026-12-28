# dora-code

Web fonts for [Dora Code](https://github.com/xenoblues/dora-code): [Fira Code](https://github.com/tonsky/FiraCode) with rounded corners, rounded Chinese and Japanese characters exactly two cells wide, and [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) icons.

圆角等宽字体 [Dora Code](https://github.com/xenoblues/dora-code) 的网页版：圆角 Fira Code + 圆角汉字 + Nerd Fonts 图标。

![Dora Code](https://raw.githubusercontent.com/xenoblues/dora-code/main/images/preview.png)

> This package is for web pages and Electron apps. It does not install the font on your system; for terminals and editors, download it from [GitHub Releases](https://github.com/xenoblues/dora-code/releases).
>
> 本包用于网页和 Electron 应用，不会把字体装进系统。终端和编辑器请到 [GitHub Releases](https://github.com/xenoblues/dora-code/releases) 下载。

## Install / 安装

```bash
npm install dora-code
```

```js
import 'dora-code';            // 400 + 700, with italics / 含斜体
```

```css
code, pre { font-family: 'Dora Code', monospace; }
```

Or from a CDN, without installing / 或直接使用 CDN：

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/dora-code@1.200.0/index.css">
```

## Choose a stylesheet / 选择样式表

| Family | 400 + 700 | One weight / 单个字重 | CJK 汉字 | Icons 图标 |
| --- | --- | --- | --- | --- |
| `Dora Code` | `dora-code` | `dora-code/450.css` | Yes 有 | One cell 1 格 |
| `Dora Code NF` | `dora-code/nf.css` | `dora-code/nf-450.css` | Yes 有 | Standard size 标准尺寸 |
| `Dora Code EN` | `dora-code/en.css` | `dora-code/en-450.css` | No 无 | One cell 1 格 |
| `Dora Code EN NF` | `dora-code/en-nf.css` | `dora-code/en-nf-450.css` | No 无 | Standard size 标准尺寸 |

Weights / 字重：`400` Regular, `450` Retina, `500` Medium, `700` Bold. Every stylesheet includes italics / 每个样式表都含斜体。

The fonts are split by `unicode-range`, so a browser downloads only the parts a page uses. The EN stylesheets are much smaller; use them if you do not need Chinese or Japanese.

字体按 `unicode-range` 分片，浏览器只下载页面用到的部分。不需要汉字时请用 EN 样式表，CSS 会小很多。

## Ligatures and stylistic options / 连字与可选样式

Ligatures are on by default. Stylistic options use OpenType features / 连字默认开启，可选样式用 OpenType 特性切换：

```css
code { font-feature-settings: 'ss11'; }     /* single-storey g / 单层 g */
code { font-variant-ligatures: none; }      /* no ligatures / 关闭连字 */
```

## License / 许可

[SIL Open Font License 1.1](https://github.com/xenoblues/dora-code/blob/main/OFL.txt). Sources and copyrights / 来源与版权：[NOTICES.md](https://github.com/xenoblues/dora-code/blob/main/NOTICES.md).
