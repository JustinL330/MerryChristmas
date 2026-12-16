# MerryChristmas 🎄✨

融合「宇宙极光星河」与「冰蓝晶体粒子」两段参考视频效果，使用 **5 种不同技术栈** 完整复现动态 3D 粒子圣诞树。

<p align="center">
  <img src="./christmas-tree.svg" alt="SVG Animated Christmas Tree" width="380" />
  <img src="./python/christmas_tree_preview.gif" alt="Python HDR Bloom Rendered Christmas Tree" width="360" />
</p>

## 5 种代码实现一览

| 版本 | 入口文件 | 核心技术 | 特色效果 |
| :--- | :--- | :--- | :--- |
| **1. 纯 SVG 动态图** | [`christmas-tree.svg`](./christmas-tree.svg) | SVG + CSS Keyframes | 可直接嵌入 GitHub README：1,500+ 3D 粒子、双螺旋流光脉冲、虹彩水晶球 + 六角晶体雪花 |
| **2. HTML5 Canvas 2D** | [`index.html`](./index.html) | 零依赖 Canvas 2D + 手写 3D 透视投影 | 五幕式完整动画（奇点电弧 → 星河光环 & 流星 → 光柱 & 双螺旋 → 3,300+ 粒子成树）、3 种主题切换、360° 拖拽、挂照片 |
| **3. WebGL Three.js + Bloom** | [`webgl/index.html`](./webgl/index.html) | Three.js + 自定义 GLSL + `UnrealBloomPass` | 20,000+ GPU 加法混合粒子、实时电影级泛光辉光、Fresnel 虹彩水晶球着色器、OrbitControls 缩放旋转、3D 照片挂件 |
| **4. 纯 WebGL2 GLSL 着色器** | [`shader/index.html`](./shader/index.html) | 零依赖原生 WebGL2 Fragment Shader | 逐像素 3D 体积光光线步进（Raymarching）生成星河圆环、螺旋光带、虹彩顶球与六角雪花眩光 |
| **5. Python HDR 辉光渲染器** | [`python/render_christmas.py`](./python/render_christmas.py) | Python + `numpy` + `Pillow` | 向量化浮点 HDR 粒子累加 + 高斯多级辉光 + Filmic 色调映射，直接导出动态 GIF（见上方右侧预览） |

## 快速运行

- **浏览器体验（Canvas 2D / WebGL / Pure GLSL）**：直接双击打开 `index.html`（或用任意本地静态服务器如 `python3 -m http.server 8000` 打开，顶部导航栏可一键切换 3 个交互版本）。
- **Python 重新渲染高清动画**：
  ```bash
  python3 python/render_christmas.py --width 600 --height 740 --frames 96 --fps 20
  ```
