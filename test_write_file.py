from functions.write_file import write_file


def main() -> None:
    test_cases = [
        ("calculator", "lorem.txt", "wait, this isn't lorem ipsum"),
        ("calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet"),
        ("calculator", "/tmp/temp.txt", "this should not be allowed"),
    ]

    for working_directory, file_path, content in test_cases:
        result = write_file(working_directory, file_path, content)
        print(f"\n=== {working_directory} / {file_path} ===")
        print(result)


if __name__ == "__main__":
    main()
