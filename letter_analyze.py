import argparse
from collections import Counter


def analyze_letter_frequency(filename):
    """
    Analyze letter frequency in a text file and display results
    from most to least frequent with percentages.
    """
    try:
        # Read the file
        with open(filename, "r", encoding="utf-8") as f:
            text = f.read()

        # Convert to lowercase and filter only a-z letters
        letters = [char.lower() for char in text if char.isalpha()]

        # Count letter frequencies
        letter_counts = Counter(letters)

        # Calculate total letters
        total = sum(letter_counts.values())

        if total == 0:
            print("No letters found in the file.")
            return

        # Sort by frequency (descending)
        sorted_letters = letter_counts.most_common()

        # Print header
        print(f"\nLetter Frequency Analysis")
        print(f"Total letters analyzed: {total}")
        print(f"\n{'Letter':<8} {'Count':<10} {'Percentage':<12}")
        print("-" * 30)

        # Print results
        for letter, count in sorted_letters:
            percentage = (count / total) * 100
            print(f"{letter:<8} {count:<10} {percentage:>6.2f}%")

        # Print unsused letters
        all_letters = set("abcdefghijklmnopqrstuvwxyz")
        unused_letters = all_letters - set(letter_counts.keys())
        if unused_letters:
            print(f"\nUnused letters: {', '.join(sorted(unused_letters))}")

    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return
    except Exception as e:
        print(f"Error: {e}")
        return


if __name__ == "__main__":
    # Set up argument parser
    parser = argparse.ArgumentParser(
        description="Analyze letter frequency in a text file.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example:
  python script.py input.txt
  python script.py document.txt
        """,
    )

    parser.add_argument("filename", type=str, help="Path to the text file to analyze")

    # Parse arguments
    args = parser.parse_args()

    # Run analysis
    analyze_letter_frequency(args.filename)
