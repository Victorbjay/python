import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys

DATA_PATH = os.path.join('data', 'metadata.csv')

def load_data(path=DATA_PATH, nrows=None):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Metadata file not found at {path}. Please download metadata.csv into data/")
    df = pd.read_csv(path, nrows=nrows)
    return df

def basic_explore(df):
    print('Shape:', df.shape)
    print('\nColumns and dtypes:\n', df.dtypes)
    print('\nMissing values:\n', df.isnull().sum().sort_values(ascending=False).head(20))
    print('\nDescribe (numerical):\n', df.describe(include='number').T)

def prepare(df):
    # convert publish_time if exists
    if 'publish_time' in df.columns:
        df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
        df['year'] = df['publish_time'].dt.year
    else:
        df['year'] = None
    # example derived column: title length
    if 'title' in df.columns:
        df['title_word_count'] = df['title'].fillna('').str.split().str.len()
    return df

def analysis(df):
    if 'year' in df.columns:
        year_counts = df['year'].value_counts().sort_index()
        print('\nPublications by year:\n', year_counts)
        plt.figure(figsize=(8,4))
        year_counts.plot(kind='bar')
        plt.title('Publications by Year')
        plt.xlabel('Year')
        plt.ylabel('Count')
        plt.tight_layout()
        plt.show()
    if 'journal' in df.columns:
        top_journals = df['journal'].value_counts().head(10)
        print('\nTop journals:\n', top_journals)
        plt.figure(figsize=(8,4))
        top_journals.plot(kind='barh')
        plt.title('Top 10 Journals')
        plt.gca().invert_yaxis()
        plt.tight_layout()
        plt.show()
    if 'title' in df.columns:
        # simple word frequency from titles (naive)
        from collections import Counter
        import re
        words = Counter()
        for t in df['title'].dropna().astype(str):
            tokens = re.findall(r"\w+", t.lower())
            words.update(tokens)
        most = words.most_common(30)
        print('\nMost common words in titles (top 30):\n', most[:30])
        # optional wordcloud
        try:
            from wordcloud import WordCloud
            wc = WordCloud(width=800, height=400).generate(' '.join(list(words.elements())))
            plt.figure(figsize=(10,4))
            plt.imshow(wc, interpolation='bilinear')
            plt.axis('off')
            plt.title('Word Cloud of Titles')
            plt.show()
        except Exception as e:
            print('WordCloud not available or failed:', e)

def main():
    try:
        df = load_data()
    except FileNotFoundError as e:
        print(e)
        sys.exit(1)
    print('Loaded data. Running basic exploration...')
    basic_explore(df)
    df = prepare(df)
    analysis(df)
    print('Done.')

if __name__ == '__main__':
    main()
