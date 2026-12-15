# 地图、材料与现场参照

## 地理数据

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。取自 [OpenStreetMap France 北京数据](https://download.openstreetmap.fr/extracts/asia/china/beijing.osm.pbf)，PBF 时间戳为 2026 年 12 月 9 日 00 时 45 分 26 秒 UTC。本包中的 OSM 派生数据库同样按 ODbL 1.0 提供，包括 geo/map.json、geo/distant.npz 和据此提取的路网等数据。

在本地平面内以东经 116.331°、北纬 39.992° 为参考点。经纬差分别乘 85,400 和 111,035。map.json 保留 19,689 条线或面记录、7,371 个带标签节点和 175 条关系。外围剪影由 23,519 个轮廓简化而成。地形来自 [Mapzen Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/)。Global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. Global ETOPO1 terrain data U.S. National Oceanic and Atmospheric Administration. [Terrain credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

重新提取的可选文件放在副本中。完整 PBF 命名为 geo/full.osm.pbf。地形是 12 张 [AWS Terrarium](https://s3.amazonaws.com/elevation-tiles-prod/terrarium/10/841/386.png) 瓦片，缩放级别 10，X 为 841 至 844，Y 为 386 至 388，分别保存到 study/terrain/10_X_Y.png。本地安装 osmium、NumPy、SciPy 和 Pillow 后，按需执行 python3 src/extract.py、python3 study/context.py terrain 或 python3 study/context.py buildings。拍摄工程和常规重建均不需要这一步。

## 表面材质

下列 20 组材质来自 [Poly Haven](https://polyhaven.com/textures)，按 [CC0](https://creativecommons.org/publicdomain/zero/1.0/) 标识下载。80 张源图的来源、分辨率和哈希见 [LICENSES/textures.json](LICENSES/textures.json)（在 `SourceKit.zip` 中位于 `art/license.json`）。

| 材质 | 来源作者 |
| --- | --- |
| [Asphalt 02](https://polyhaven.com/a/asphalt_02) | Rob Tuytel |
| [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden, Sergej Majboroda |
| [Bark Platanus](https://polyhaven.com/a/bark_platanus) | Dimitrios Savva |
| [Brick Pavement 02](https://polyhaven.com/a/brick_pavement_02) | Charlotte Baglioni |
| [Brick Wall 003](https://polyhaven.com/a/brick_wall_003) | Rob Tuytel, Dimitrios Savva |
| [Chinese Hackberry Bark](https://polyhaven.com/a/chinese_hackberry_bark) | Charlotte Baglioni |
| [Concrete Floor 02](https://polyhaven.com/a/concrete_floor_02) | Rob Tuytel |
| [Concrete Floor Worn 02](https://polyhaven.com/a/concrete_floor_worn_02) | Dimitrios Savva |
| [Concrete Panels](https://polyhaven.com/a/concrete_panels) | Amal Kumar |
| [Concrete Pavement](https://polyhaven.com/a/concrete_pavement) | Charlotte Baglioni |
| [Concrete Pavers 03](https://polyhaven.com/a/concrete_pavers_03) | Charlotte Baglioni |
| [Concrete Tile Facade](https://polyhaven.com/a/concrete_tile_facade) | Charlotte Baglioni |
| [Concrete Wall 004](https://polyhaven.com/a/concrete_wall_004) | Dario Barresi, Charlotte Baglioni |
| [Granite Tile 03](https://polyhaven.com/a/granite_tile_03) | Charlotte Baglioni |
| [Grey Plaster](https://polyhaven.com/a/grey_plaster) | Rob Tuytel |
| [Leafy Grass](https://polyhaven.com/a/leafy_grass) | Charlotte Baglioni |
| [Painted Metal Shutter](https://polyhaven.com/a/painted_metal_shutter) | Dario Barresi, Rico Cilliers, Charlotte Baglioni |
| [Pavement 02](https://polyhaven.com/a/pavement_02) | Dario Barresi, Charlotte Baglioni |
| [Sparse Grass](https://polyhaven.com/a/sparse_grass) | Amal Kumar |
| [White Bricks](https://polyhaven.com/a/white_bricks) | Rob Tuytel |

## 车辆和字体

11 款 GLB 原型取自 Mint 的下列 CC0 条目。车辆配色、车牌、局部构造和运动由本工程处理。文件校验见 [LICENSES/vehicles.json](LICENSES/vehicles.json)（在 `SourceKit.zip` 中位于 `art/vehicles/cc0.json`）。

- [realistic-modern-car](https://mint.gg/free-3d-models/realistic-modern-car)
- [black-sedan-car](https://mint.gg/free-3d-models/black-sedan-car)
- [silver-sedan-car](https://mint.gg/free-3d-models/silver-sedan-car)
- [compact-suv](https://mint.gg/free-3d-models/compact-suv)
- [electric-minivan](https://mint.gg/free-3d-models/electric-minivan)
- [blue-sedan-car](https://mint.gg/free-3d-models/blue-sedan-car)
- [red-crossover-suv](https://mint.gg/free-3d-models/red-crossover-suv)
- [navy-blue-luxury-sedan](https://mint.gg/free-3d-models/navy-blue-luxury-sedan)
- [electric-station-wagon](https://mint.gg/free-3d-models/electric-station-wagon)
- [white-suv](https://mint.gg/free-3d-models/white-suv)
- [blue-electric-hatchback](https://mint.gg/free-3d-models/blue-electric-hatchback)

[Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc) 随附完整字体授权文本 [LICENSES/OFL.txt](LICENSES/OFL.txt)（在 `SourceKit.zip` 中位于 `art/OFL.txt`）。Copyright 2014-2021 Adobe，SIL Open Font License 1.1。城市里可见的品牌、楼名与机构标识归相应权利人。

## 现场参照

以下公开资料用于手工判断位置、比例和外观。外部影像留在原网站。独立对照机位的网址及说明见 study/observations.csv。街景与现场记录跨越不同年份。普通楼层、门店、住宅院落和背面等缺少实测处为推定。

- [OpenStreetMap 五道口街区](https://www.openstreetmap.org/#map=17/39.99145/116.32940)
- [Esri World Imagery 东区影像](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=12949190.754667433%2C4863929.256713685%2C12950754.962968979%2C4865237.8294997765&bboxSR=3857&size=3600%2C3000&imageSR=3857&format=jpg&f=image)
- [西区影像](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=12948408.650516663%2C4864452.665123864%2C12949842.50812641%2C4865761.30693141&bboxSR=3857&size=3300%2C3000&imageSR=3857&format=jpg&f=image)
- [华清嘉园局部](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=12950005.446491156%2C4864099.361419392%2C12950331.323220642%2C4864478.836268959&bboxSR=3857&size=1000%2C1160&imageSR=3857&format=jpg&f=image)
- [Mapzen 地形瓦片](https://registry.opendata.aws/terrain-tiles/)
- [北京地铁的站点资料](https://www.bjsubway.com/station/xltcx/line13/2013-08-22/77.html?sk=1)
- [服务设施页](https://www.bjsubway.com/station/fwss/line13/2013-08-22/77.html)
- [站房轮廓](https://www.openstreetmap.org/way/72591068)
- [东立面](https://commons.wikimedia.org/wiki/File:Eastern_fa%C3%A7ade_of_Wudaokou_Station_%2820161031102504%29.jpg)
- [西侧实拍](https://commons.wikimedia.org/wiki/File:Wudaokou_%28Fifth_Level_Crossing%29_Subway_Station_Building,_Beijing.JPG)
- [路面慢行环境图 4-4](https://www.nrdc.cn/Public/uploads/2023-10-25/6538da65e33b3.pdf#page=31)
- [新车报道](https://xinwen.bjd.com.cn/content/s67c1b307e4b068c68f106415.html)
- [13 001 进站](https://commons.wikimedia.org/wiki/File:13_001_entering_Wudaokou_%2820250308101844%29.jpg)
- [13 006 夜间进站](https://commons.wikimedia.org/wiki/File:13_006_entering_Wudaokou_%2820251212180732%29.jpg)
- [客室照片](https://commons.wikimedia.org/wiki/File:Interior_of_13_0014_%2820250307191627%29.jpg)
- [既有车辆参数](https://www.crrcgc.cc/crrcgc/2015-06/04/article_BE01A6CF8E1844ACBE93E64503D641C6.html)
- [京张铁路遗址公园设计与建成照片](https://www.geores.com.cn/la/CN/abstract/article/1673-1530/74368)
- [校史资料](https://xsg.tsinghua.edu.cn/info/1003/3329.htm)
- [现场照片](https://www.tsinghua.org.cn/info/1952/38636.htm)
- [优盛大厦轮廓](https://www.openstreetmap.org/way/33457828)
- [东侧建筑轮廓](https://www.openstreetmap.org/way/868296025)
- [屋顶局部](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=12950061.497288628%2C4864448.739458052%2C12950220.525132619%2C4864714.3796804575&bboxSR=3857&size=488%2C812&imageSR=3857&format=jpg&f=image)
- [改造报道](https://xinwen.bjd.com.cn/content/s60c0c0e0e4b09695307120ba.html)
- [屋顶花园资料](https://www.bjysds.cn/)
- [夜间步行视频](https://www.youtube.com/watch?v=Q_qxxhVkaXI)
- [住区边界](https://www.openstreetmap.org/way/473654608)
- [北京市住建委资料第 4 页](https://zjw.beijing.gov.cn/bjjs/gcjs/sznj/zjcg/sz/10934391/2021020215490162055.pdf#page=4)
- [住宅实景](https://www.sohu.com/a/148899769_221389)
- [住区视频](https://www.youtube.com/watch?v=C_2iMhsjz50)
- [街景全貌](https://mapsv0.bdimg.com/?qt=pr3d&fovy=73&quality=90&panoid=0900220012230103103456483AP&heading=176&pitch=4&width=960&height=600)
- [近景](https://mapsv0.bdimg.com/?qt=pr3d&fovy=20&quality=90&panoid=0900220012230103103454014AP&heading=167&pitch=4&width=960&height=600)
- [清华大学建筑设计研究院](https://www.thad.com.cn/front/page/roll_info?id=160442)
- [校史馆](https://xsg.tsinghua.edu.cn/info/1003/2288.htm)
- [《清华的校门》](https://www.tsinghua.edu.cn/info/1365/81268.htm)
- [转角街景](https://mapsv0.bdimg.com/?qt=pr3d&fovy=73&quality=90&panoid=0900220012221231103024069AP&heading=143&pitch=12&width=960&height=600)
- [内院街景](https://mapsv0.bdimg.com/?qt=pr3d&fovy=73&quality=90&panoid=0900220012221231103020428AP&heading=145&pitch=11&width=960&height=600)
- [店铺点位](https://www.openstreetmap.org/node/9348880599)
- [仍可见东升大厦旧址](https://www.openstreetmap.org/way/33457835)
- [北京市政府 2026 年 4 月的报道](https://www.beijing.gov.cn/fuwu/lqfw/gggs/202604/t20260401_4571735.html)
- [清华大学人工智能学院](https://collegeai.tsinghua.edu.cn/xygk/xyjj.htm)
- [FTA 项目实拍与图纸](https://www.archina.com/index.php?a=show&g=works&id=160462&m=index)
- [北京日报现场照片](https://peking.bjd.com.cn/content/s69d8e8ede4b0cd719ea054fa.html)
- [央视《焦点访谈》](https://tv.cctv.com/2026/05/15/VIDEInJXyp3INTAzDX1inhsk260515.shtml)
