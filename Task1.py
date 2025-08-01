import matplotlib.pyplot as plt
import string
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import requests
import os

def get_text(url: str) -> str:
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print("error: ", e)
        return ""

def remove_punctuation(text: str) -> str:
    translator = str.maketrans("", "", string.punctuation)
    return text.translate(translator)

def map_function(word: str):
    return word.lower(), 1

def shuffle_function(mapped_values):
    shuffled = defaultdict(list)
    for key, value in mapped_values:
        shuffled[key].append(value)
    return shuffled.items()

def reduce_function(key_values):
    key, values = key_values
    return key, sum(values)

def map_reduce(text: str) -> dict:
    text = remove_punctuation(text)
    words = [w for w in text.lower().split() if w]
    with ThreadPoolExecutor() as executor:
        mapped_values = list(executor.map(map_function, words))
    shuffled_values = shuffle_function(mapped_values)
    with ThreadPoolExecutor() as executor:
        reduced_values = list(executor.map(reduce_function, shuffled_values))
    return dict(reduced_values)

def sort_dict_by_value(d: dict, reverse=True, limit=None) -> dict:
    sorted_items = sorted(d.items(), key=lambda item: item[1], reverse=reverse)
    if limit:
        return dict(sorted_items[:limit])
    else:
        return dict(sorted_items)

def visualize_top_words(data: dict, title, xlabel, ylabel):
    words = list(data.keys())
    frequencies = list(data.values())
    plt.figure(figsize=(10, 6))
    plt.barh(words, frequencies, color='lightblue')
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.savefig("top_words.png")
    # plt.show() # donk work on mac

if __name__ == "__main__":
    url = "https://www.gutenberg.org/files/345/345-0.txt"  # Dracula
    text = get_text(url)
    if text:
        word_counts = map_reduce(text)
        most_frequent_words = sort_dict_by_value(word_counts, limit=10)
        visualize_top_words(most_frequent_words, title="Most Frequent Words",
                            xlabel="Frequency", ylabel="Words")
        os.system("open top_words.png")
    else:
        print("Error: Failed to get text from URL.")