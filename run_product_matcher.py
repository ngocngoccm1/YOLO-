from modules.product_matcher.streamlit_app import ProductMatcherApp


def main() -> None:
    """Run the standalone product matcher app."""
    ProductMatcherApp().run()


if __name__ == "__main__":
    main()
