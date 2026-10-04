# 数据与计算审计

## 输入与依赖

- 主表：项目根目录 `gotta_asteroids.fits`，56,230行、164列，SHA见statistics.json。其行数、目标数、旧残差和几何统计复现送审值，属于说明§5.6的 **Case B**，需要整体同步。
- 主表为已有流水线产物，沿用原质量/星源排除结果，不重跑或重新定义Gaia筛选。曝光-源及曝光-目标键无重复，不额外去重。
- Fig.1输入为 `reviewer_figures_20260701/source_data/20250204_matched_asteroids.fits` 及 `stpxl-0592_20250204_0001_3.fits.gz`。原图31关联有4条超1″，原统计主表本就只含其余27条，不能从55,767再减4。
- 原始数据及旧工作区均未覆盖；绘图辅助脚本冻结至scripts/vendor，SHA见plotting_provenance.json。

## 列映射

| 用途 | 实际列/处理 | 单位与定义 |
|---|---|---|
| 身份 | query_id | 唯一目标标识，沿用旧字符串规范化 |
| 曝光/源 | source_file, objID | 原始键；文件名有FITS定长截断，未改写 |
| 时间 | epoch | 曝光中点MJD UTC |
| 测量方向 | RA_Win, DEC_Win | deg，按已有生成代码确认 |
| 星历方向 | ra, dec | 同历元预测方向，deg |
| 距离 | SkyCoord.separation | arcsec，球面距离，不是Gaia距离 |
| RA分量 | wrapped(RA_Win-ra) × cos(dec) × 3600 | arcsec，预测赤纬cos因子 |
| Dec分量 | (DEC_Win-dec) × 3600 | arcsec |
| 孔径测光 | Mag_Aper4, MagErr_Aper4, Flux_Aper4及对应误差 | 沿用原最优孔径及无效值处理 |
| 轨道元素 | orbit_elements_a/e/i | 原字符串含单位，沿用解析函数，AU/无量纲/deg |
| 分类 | object_orbit_class_code/name, object_neo, object_pha | 沿用原类型，PHA属于NEO子集 |
| 已存几何 | r_AU, delta_AU, phase_deg, ang_rate_arcsec_hour | AU、AU、deg、arcsec/hour，保持已存值 |
| 太阳距角 | 本轮新算elongation_deg | deg，Sun–observer–asteroid |

选择为 `isfinite(s) & (s >= 0) & (s <= 1)`。56230→55767，剔除463（0.8234%）；16053→15957，73夜/588天区不变。逐行mask及原行号在selection_mask.csv.gz/removed_associations.csv。

球面距离与旧切平面距离最大差8.58×10⁻⁷ arcsec，不改变阈值内外成员。RMS定义为sqrt(mean(residual²))，不减均值；径向与坐标分量平方和相容。

## 太阳距角错误及修复

旧solar_elongation_degrees把有限距离的get_sun(t)从地心GCRS变到ICRS，原点随之成为太阳系质心，得到太阳的质心方向，错误地与观测者看小行星的方向比较，导致中位数90.16445°。

修复采用Astropy本地builtin星历，太阳位置减去地球及兴隆站点位置，再与同一ICRF轴系的预测方向求夹角；太阳方向迭代3次光行时。站点沿用原程序经度117.575°、纬度40.393°、海拔960m，历元为曝光中点MJD UTC。检查Aleph实现，确认其生成同轴系的光行时修正方向。

- 不筛选时正确中位数141.823259746°；筛选后141.813349821°。大幅改变来自原点错误，不能归因于1″筛选。
- 跨6个月、各距角区间选30条，用独立get_body太阳方向/参考系变换核对，最大差0.003465 arcsec。
- 由已存距离作三角形量级检查，最大差0.030327°；距离来自另一套增补星历，近180°几何会放大差异。不以该量级检查替代同参考系验证。
- phase angle保持已存值，未与太阳距角互换，也未用180°减去相位角。
- IERS表固定为reference/finals2000A.all，来源https://datacenter.iers.org/data/9/finals2000A.all，SHA见statistics.json；复现关闭自动下载。
- 旧twilight_elongation_test_20260702也使用了错误太阳方向，其晨昏因果解释本轮不采用；保留目录供追溯。

定义：[JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html)；参考系：[Astropy get_sun](https://docs.astropy.org/en/latest/api/astropy.coordinates.get_sun.html)、[GCRS](https://docs.astropy.org/en/stable/api/astropy.coordinates.GCRS.html)。

## 母样本、有效值、展示范围

- Fig.7直方图55,767条且计数相等；有效孔径星等55,765条，其中55,762条位于10–21mag展示范围。密度只改变实际点颜色，无KDE越界尾。
- Fig.7分箱为0.5mag、至少40条，重算median/p16/p84；稀疏处NaN断开。
- Fig.8额外要求有限正角速度，共55,661条；0.7–150 arcsec/h范围显示55,521条，低端48、高端92条仅不显示，仍参与总体统计；106条缺失速度不从其他统计剔除。
- Fig.8沿用20个对数分箱，边界为显示样本0.2–99.8百分位、至少20条，具体边界/计数见fig8_rate_bins.csv。
- Fig.5太阳距角55,767条，其他三列各55,661条；距离超出原图范围的记录仍在总体统计中。
- Fig.3/4/6/9保留原布局、视野、字体和分类样式，按新样本重算。Fig.9为唯一目标a/e位置，颜色及点大小表示新计数。
- astrometry_by_magnitude_old/new.csv及astrometry_by_rate_old/new.csv是新旧比较用宽分箱，区别于图7/8的展示分箱。本次ZIP仅有4张表，没有引用的旧分箱TeX表不新增入正文。

## 增补来源与光变边界

作者于2026-10-04确认：继续使用当前星表，轨道元数据标签不作为修改依据，方法描述以论文为准。该项已解决，不再列为待办。本轮实际处理为：太阳距角本地重新计算；其他几何列沿用已存值并按同一mask重统计，未重新远程查询。原始SBDB/Horizons来源标签仅作为输入追溯信息保留，不据此回滚送审稿的本地增补表述。

24个光变候选中，本表仅出现6个目标、23条记录，均通过1″；其余18个未出现。lightcurve_filter_impact.csv的0只表示本表未出现，不能证明没有测量或其完整光变数据不受影响。保留全部光变科学数据待合作者。
