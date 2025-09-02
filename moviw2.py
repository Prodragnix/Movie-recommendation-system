import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from textblob import TextBlob
from colorama import init,Fore
import time
import sys
init(autoreset=True)
def load(file='imdb_top_1000.csv'):
    try:
        df=pd.read_csv(file)
        df['combined_features'] = df['Genre'].fillna('') + ' ' + df['Overview'].fillna('')
        return df
    except FileNotFoundError:
        print(Fore.RED + f"Error: The file '{file}' was not found.")
        exit()

movies_df = load()
tfidf=TfidfVectorizer(stop_words='english')
tfidf_matrix=tfidf.fit_transform(movies_df['combined_features'])
cosine_sim=cosine_similarity(tfidf_matrix,tfidf_matrix)
def list_genres(df):
    return sorted(set(genre.strip() for sublist in df['Genre'].dropna().str.split(', ') for genre in sublist))
genres=list_genres(movies_df)
def recommend(genre=None,mood=None,rating=None,top_n=5):
    filtered_df=movies_df
    if genre:filtered_df=filtered_df[filtered_df['Genre'].str.contains(genre,case=False,na=False)]
    if rating:
        filtered_df=filtered_df[filtered_df['IMDB_Rating']>=rating]
    filtered_df=filtered_df.sample(frac=1).reset_index(drop=True)
    recommendations=[]
    for idx,row in filtered_df.iterrows():
        overview=row['Overview']
        if pd.isna(overview):
            continue
        polarity=TextBlob(overview).sentiment.polarity
        if (mood and ((TextBlob(mood).sentiment.polarity<0 and polarity>0) or polarity>=0))or not mood:
            recommendations.append((row['Series_Title'],polarity))
        if len(recommendations)==top_n:
            break
        return recommendations if recommendations else 'No suitable movie recommendations found in database :('
def display_recommendations(recs,name):
    print(Fore.YELLOW+f'\nAI_Analysed Movie Recommendarions for {name}')
    for idx,(title,polarity) in enumerate(recs,1):
        sentiment='Postive' if polarity >0 else 'Negative' if polarity < 0 else 'Neutral'
        print(f'{Fore.CYAN}{idx}.{title}(Polarity: {polarity:.2f} - {sentiment})')
def processing_animation():
    for _ in range(3):
        print(Fore.YELLOW +'.',end='',flush=True)
        time.sleep(0.5)

def handle_ai(name):
    print(Fore.BLUE+'\n Let me find out the perfect movie for you based on your preferences!\n')
    print(Fore.GREEN+'Available Genres:\n',end='')
    for idx,genre in enumerate(genres,1):
        print(f'{Fore.CYAN}{idx}. {genre}')
    print()
    while True:
        genre_input=input(Fore.YELLOW+f'Enter genre number or name:\n{name}> ').strip()
        if genre_input.isdigit() and 1 <= int(genre_input) <= len(genres):
            genre=genres[int(genre_input)-1] 
            break
        elif genre_input.title() in genres:
            genre=genre_input.title()
            break
        print(Fore.RED+'||| INVALID INPUT|||\n  Please try again')
    mood=input(Fore.YELLOW+f'How do you feel today? Describe your mood...\n(This will help us chose a more suitable movie!)\n{name}> ')
    print(Fore.BLUE+'\nAnalysing mood',end='',flush=True)
    processing_animation()
    polarity=TextBlob(mood).sentiment.polarity
    mood_desc='positive' if polarity >0 else 'negative' if polarity <0 else 'neutral'
    print(f'\n{Fore.GREEN}Your mood is {mood_desc} (Polarity : {polarity:.2f}).\n')
    while True:
        rating_input=input(Fore.YELLOW+f"Enter minimum IMDB rating (7.6 - 9.3) or use command 'skip':\n{name}> ").strip()
        if rating_input.lower()=='skip':
            rating = None
            break
        try:
            rating=float(rating_input)
            if 7.6<=rating <= 9.3:
                break
            print(Fore.RED+'|||RATING OUT OF RANGE|||\n     ...Try again...')
        except ValueError:
            print(Fore.RED+'||| INVALID INPUT|||\n  Please try again')
    print(f'{Fore.BLUE}\nFinding movies for {name}',end='',flush=True)
    processing_animation()
    recs=recommend(genre=genre,mood=mood,rating=rating,top_n=5)
    if isinstance(recs,str):
        print(Fore.RED + recs + '\n')
    else:
        display_recommendations(recs,name)
    while True:
        action=input(Fore.YELLOW+f'\nWould you like more recommendations? (yes/no):\n{name}> ').strip().lower()
        if action =='no':
            print(print(Fore.GREEN + f'\nEnjoy your movie picks, {name}!!!'))
            break
        elif action=='yes':
            recs=recommend(genre=genre,mood=mood,rating=rating,top_n=5)
            if isinstance(recs,str):
                print(Fore.RED+recs+'\n')
            else:
                display_recommendations(recs,name)
        else:
            print(Fore.RED+'||| INVALID INPUT|||\n  Please try again')
def main():
    print(Fore.BLUE+'Welcome to you Personal Movie Recommendation Asisstant!\n')
    name=input(Fore.YELLOW+'What is your name?\n> ')
    print(f'\n{Fore.GREEN}Great to meet you, {name}!\n')
    handle_ai(name)
if __name__=='__main__':
    main()