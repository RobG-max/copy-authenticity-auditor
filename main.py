from textblob import TextBlob
from nltk.sentiment.vader import SentimentIntensityAnalyzer

import nltk
nltk.download('vader_lexicon', quiet=True)

user_text = input("Enter your text here: ")

# Using TextBlob
blob = TextBlob(user_text)
print(f"TextBlob Polarity: {blob.sentiment.polarity}")

# Using VADER - Initialize the module
vader = SentimentIntensityAnalyzer()

#create the dictionary of scores
scores = vader.polarity_scores(user_text)

#extract the scores
neg_score = scores['neg']*100
pos_score = scores['pos']*100
neu_score = scores['neu']*100
compound_score = scores['compound']
is_neutral_trap = neu_score>90

#Calculate Words - User Input
words = user_text.lower().split()
word_count = len(words)

#Ratio-based Mixed Message Check
is_mixed = False
if neg_score > 5 and pos_score > 5:
    ratio = max(neg_score, pos_score) / min(neg_score, pos_score)
    is_mixed = ratio < 1.8  # Closer to 1.0 means they are very balanced

# Hype Check
is_hype = compound_score > 0.85 and len(words) < 15

#Authority (Passive Check)
weak_verbs = ['is', 'was', 'were', 'be', 'being', 'been', 'am']
weak_count =sum(1 for word in words if word in weak_verbs)
is_passive = weak_count /len(words) > 0.2 if len(words)>0 else False

#Friction Check
friction_words = ['hard', 'difficult', 'try', 'struggle', 'fail', 'but', 'problem']
friction_count = sum(1 for word in friction_words if word in words)

# create a list to hold extra tips
extra_tips= []

#setup the response
if is_mixed:
    vibe = 'High Contrast'
    suggestion = "You are balancing heavy pain with heavy pleasure."
    extra_tips.append("⚠️PRO TIP: High contrast detected! You're using a lot of 'Pain' and 'Pleasure' words. "
                      "Ensure your transition from the problem to the solution feels smooth, not jarring.")
elif is_hype:
    vibe = 'High Intensity / Hype'
    suggestion = "This is high intensity copy."
    extra_tips.append("⚠️PRO TIP: This is hitting the 'Hype' zone. "
                      "Make sure this much intensity doesn't sacrifice grounded authenticity.")

elif compound_score >= 0.05:
    vibe= 'Positive'
    suggestion = 'Great Energy! Your score is positive. Try adding a strong call to action.'

elif compound_score <= -0.05:
    vibe = 'Negative'
    suggestion = "This feels a bit Heavy! Try switching out some 'friction' words."

elif is_neutral_trap:
    vibe = 'Too Factual / Boring'
    suggestion = "Your copy is extremely factual and lacks engagement energy"
    extra_tips.append("⚠️PRO TIP: This copy is over 90% neutral. It's 'safe,' but safe is often boring. "
                      "Don't be afraid to take a stand to build authenticity.")

else:
    vibe = 'Balanced'
    suggestion = 'This is a balanced, straightforward message. Make it more exciting by adding emojis or high energy words'


# Add the Authority Tip regardless of vibe
if is_passive:
    extra_tips.append("⚠️ PRO TIP: Authority Alert! You're using a lot of 'passive' verbs (is, was, am). "
                      "Try using stronger action verbs to sound more certain.")

#Check for Friction
if friction_count > 2:
    extra_tips.append("⚠️ PRO TIP: High Friction! Words like 'try' or 'hard' signal effort. "
                       "Focus on the ease of the transformation.")

print(f'Overall Vibe: {vibe}')
print(f'Breakdown: {neg_score}% Negative | {pos_score}% Positive')
print(f'Suggested Action: {suggestion}')

for tip in extra_tips:
    print(tip)

print(scores)

