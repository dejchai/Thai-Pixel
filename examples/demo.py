"""Runnable examples for the Thai-Pixel API."""

from thaipixel import render_thai


def main():
    image = render_thai(
        "แพ้ = ชนะ",
        mode="image",
        pixel_cols=100,
        output_width=1200,
        palette="neon-yellow-pink",
        glitch=0.4,
    )
    image.save("pae.png")
    print("saved pae.png")

    print(render_thai("แพ้ = ชนะ", mode="ansi", pixel_cols=80))
    print(render_thai("แพ้ = ชนะ", mode="text", pixel_cols=80))


if __name__ == "__main__":
    main()