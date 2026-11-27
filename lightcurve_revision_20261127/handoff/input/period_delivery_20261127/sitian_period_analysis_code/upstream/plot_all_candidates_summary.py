
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import re
import gc

# ==========================================
# 1. 配置
# ==========================================

ROOT_DIRS = [
    Path("/mnt/nfs2/TMTS-asteroids/sfft_test/diff_dr_1904"),
    Path("/mnt/nfs2/TMTS-asteroids/sfft_test/diff_dr_2025+"),
    Path("/mnt/nfs2/TMTS-asteroids/sfft_test/diff_dr2_2"),
    Path("/mnt/nfs2/TMTS-asteroids/sfft_test/diff_dr3_2"),
]

CANDIDATES = [1, 2, 3]

PANEL_WIDTH = 1100
PANEL_HEIGHT = 750

MARGIN = 30
GAP_X = 20
GAP_Y = 20
TITLE_HEIGHT = 65
ROW_LABEL_HEIGHT = 35

# ==========================================
# 2. 字体
# ==========================================

def load_font(size):

    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]

    for path in font_paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


font_title = load_font(35)
font_label = load_font(25)
font_missing = load_font(24)

def normalize_asteroid_number(value):
    value = str(value).strip()

    if value.isdigit():
        return str(int(value))

    if re.fullmatch(r"\d+\.0+", value):
        return str(int(value.split(".")[0]))

    return None

# ==========================================
# 3. 文件名匹配
# ==========================================

single_pattern = re.compile(
    r"^(.+?)_(\d{8})_cleaned_candidate_(\d+)"
    r"_phase(_P_period_error_scan)?\.png$"
)

multi_pattern = re.compile(
    r"^(.+?)_multinight_candidate_(\d+)"
    r"(_P_period_error_scan)?\.png$"
)


# ==========================================
# 4. 绘制单张图片
# ==========================================

def draw_panel(
    canvas,
    draw,
    path,
    x,
    y,
    label,
):

    draw.text(
        (x, y),
        label,
        font=font_label,
        fill="black"
    )

    image_y = y + ROW_LABEL_HEIGHT

    if path is None:

        draw.rectangle(
            [
                x,
                image_y,
                x + PANEL_WIDTH,
                image_y + PANEL_HEIGHT,
            ],
            outline="#BBBBBB",
            width=2
        )

        draw.text(
            (x + 30, image_y + 30),
            "Image not found",
            font=font_missing,
            fill="#888888"
        )

        return

    with Image.open(path) as source:
        img = source.convert("RGB")

    img.thumbnail(
        (PANEL_WIDTH, PANEL_HEIGHT),
        Image.Resampling.LANCZOS
    )

    paste_x = x + (PANEL_WIDTH - img.width) // 2
    paste_y = image_y + (PANEL_HEIGHT - img.height) // 2

    canvas.paste(
        img,
        (paste_x, paste_y)
    )

    img.close()


# ==========================================
# 5. 生成一张候选汇总图
# ==========================================

def create_summary(
    asteroid_number,
    title_suffix,
    candidate_data,
    output_file,
):

    if not any(
        candidate_data.get(c)
        for c in CANDIDATES
    ):
        return False

    rows = len(CANDIDATES)

    canvas_width = (
        MARGIN * 2
        + PANEL_WIDTH * 2
        + GAP_X
    )

    row_height = (
        PANEL_HEIGHT
        + ROW_LABEL_HEIGHT
        + GAP_Y
    )

    canvas_height = (
        MARGIN * 2
        + TITLE_HEIGHT
        + rows * row_height
    )

    canvas = Image.new(
        "RGB",
        (canvas_width, canvas_height),
        "white"
    )

    draw = ImageDraw.Draw(canvas)

    draw.text(
        (MARGIN, MARGIN),
        f"Asteroid {asteroid_number} | {title_suffix}",
        font=font_title,
        fill="black"
    )

    for index, candidate in enumerate(CANDIDATES):

        y = (
            MARGIN
            + TITLE_HEIGHT
            + index * row_height
        )

        data = candidate_data.get(candidate, {})

        phase_path = data.get("phase")
        scan_path = data.get("scan")

        x_left = MARGIN
        x_right = (
            MARGIN + PANEL_WIDTH + GAP_X
        )

        draw_panel(
            canvas,
            draw,
            phase_path,
            x_left,
            y,
            f"Candidate {candidate} | Phase"
        )

        draw_panel(
            canvas,
            draw,
            scan_path,
            x_right,
            y,
            f"Candidate {candidate} | Period Error Scan"
        )

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    canvas.save(
        output_file,
        optimize=True
    )

    canvas.close()
    del canvas, draw
    gc.collect()

    return True


# ==========================================
# 6. 处理单夜候选
# ==========================================

def process_single_night(
    asteroid_dir,
):

    asteroid_number = normalize_asteroid_number(asteroid_dir.name)

    base_dir = (
        asteroid_dir
        / "period_analysis"
        / "local_fourier_candidates"
        / "cleaned"
    )

    if not base_dir.is_dir():
        return 0

    image_dict = {}

    for candidate in CANDIDATES:

        candidate_dir = (
            base_dir / f"candidate_{candidate}"
        )

        if not candidate_dir.is_dir():
            continue

        for file in candidate_dir.glob("*.png"):

            match = single_pattern.fullmatch(
                file.name
            )

            if not match:
                continue

            (
                asteroid,
                date,
                candidate_num,
                scan_suffix,
            ) = match.groups()

            if normalize_asteroid_number(asteroid) != asteroid_number:

                continue

            candidate_num = int(candidate_num)

            if candidate_num != candidate:
                continue

            image_type = (
                "scan" if scan_suffix else "phase"
            )

            image_dict.setdefault(
                date, {}
            ).setdefault(
                candidate, {}
            )[image_type] = file

    count = 0

    # 每个日期单独生成一张总图
    for date in sorted(image_dict):

        output_file = (
            base_dir
            / f"{asteroid_number}_{date}_cleaned_candidates_summary.png"
        )

        if output_file.is_file():
            print(f"  ↷ 单夜 {date}: 已存在，跳过")
            continue

        success = create_summary(
            asteroid_number=asteroid_number,
            title_suffix=f"{date} | Cleaned",
            candidate_data=image_dict[date],
            output_file=output_file,
        )

        if success:
            count += 1
            print(
                f"  ✔ 单夜 {date}: {output_file}"
            )

    return count


# ==========================================
# 7. 处理多夜候选
# ==========================================

def process_multi_night(
    asteroid_dir,
):

    asteroid_number = normalize_asteroid_number(asteroid_dir.name)

    multi_dir = (
        asteroid_dir
        / "period_analysis"
        / "multinight"
    )

    if not multi_dir.is_dir():
        return 0

    candidate_data = {}

    for file in multi_dir.glob("*.png"):

        match = multi_pattern.fullmatch(
            file.name
        )

        if not match:
            continue

        (
            asteroid,
            candidate_num,
            scan_suffix,
        ) = match.groups()

        if normalize_asteroid_number(asteroid) != asteroid_number:
            continue

        candidate_num = int(candidate_num)

        if candidate_num not in CANDIDATES:
            continue

        image_type = (
            "scan" if scan_suffix else "phase"
        )

        candidate_data.setdefault(
            candidate_num, {}
        )[image_type] = file

    if not candidate_data:
        return 0

    output_file = (
        multi_dir
        / f"{asteroid_number}_multinight_candidates_summary.png"
    )

    if output_file.is_file():
        print("  ↷ 多夜: 汇总图已存在，跳过")
        return 0

    success = create_summary(
        asteroid_number=asteroid_number,
        title_suffix="Multinight",
        candidate_data=candidate_data,
        output_file=output_file,
    )

    if success:
        print(
            f"  ✔ 多夜: {output_file}"
        )
        return 1

    return 0


# ==========================================
# 8. 处理单颗小行星
# ==========================================

def process_one_asteroid(
    asteroid_dir,
):

    single_count = process_single_night(
        asteroid_dir
    )

    multi_count = process_multi_night(
        asteroid_dir
    )

    return single_count, multi_count


# ==========================================
# 9. 批量处理所有小行星
# ==========================================

# ==========================================
# 9. 批量处理四个目录
# ==========================================

def main():

    grand_total_single = 0
    grand_total_multi = 0

    grand_success = 0
    grand_skipped = 0
    grand_failed = 0

    for root_dir in ROOT_DIRS:

        print("\n" + "=" * 70)
        print(f"开始处理目录: {root_dir.name}")
        print(f"完整路径: {root_dir}")
        print("=" * 70)

        if not root_dir.is_dir():
            print(f"目录不存在，跳过: {root_dir}")
            continue

        asteroid_dirs = sorted(
            [
                p for p in root_dir.iterdir()
                if p.is_dir()
                and normalize_asteroid_number(p.name) is not None
            ],
            key=lambda p: (
                int(normalize_asteroid_number(p.name)),
                p.name
            )
        )

        print(f"小行星目录数: {len(asteroid_dirs)}")

        total_single = 0
        total_multi = 0

        success_asteroids = 0
        skipped_asteroids = 0
        failed_asteroids = 0

        for index, asteroid_dir in enumerate(
            asteroid_dirs, 1
        ):

            print(
                f"\n[{root_dir.name}] "
                f"[{index}/{len(asteroid_dirs)}] "
                f"处理小行星 {asteroid_dir.name}"
            )

            try:

                single_count, multi_count = (
                    process_one_asteroid(
                        asteroid_dir
                    )
                )

                total_single += single_count
                total_multi += multi_count

                if single_count + multi_count > 0:
                    success_asteroids += 1
                else:
                    skipped_asteroids += 1

            except Exception as e:

                failed_asteroids += 1

                print(
                    f"  ✘ 处理失败: {e}"
                )

        # ======================================
        # 当前目录统计
        # ======================================

        print("\n" + "=" * 60)
        print(f"目录完成: {root_dir.name}")
        print(f"成功小行星数: {success_asteroids}")
        print(f"跳过小行星数: {skipped_asteroids}")
        print(f"失败小行星数: {failed_asteroids}")
        print(f"单夜汇总图数: {total_single}")
        print(f"多夜汇总图数: {total_multi}")
        print("=" * 60)

        grand_total_single += total_single
        grand_total_multi += total_multi

        grand_success += success_asteroids
        grand_skipped += skipped_asteroids
        grand_failed += failed_asteroids

    # ======================================
    # 四个目录总统计
    # ======================================

    print("\n" + "=" * 70)
    print("全部四个目录处理完成")
    print("=" * 70)

    print(f"成功小行星数: {grand_success}")
    print(f"跳过小行星数: {grand_skipped}")
    print(f"失败小行星数: {grand_failed}")

    print(f"单夜汇总图总数: {grand_total_single}")
    print(f"多夜汇总图总数: {grand_total_multi}")

    print("=" * 70)


if __name__ == "__main__":
    main()
