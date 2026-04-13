import streamlit as st
from textblob import TextBlob
from nltk.sentiment.vader import SentimentIntensityAnalyzer

import nltk
nltk.download('vader_lexicon', quiet=True)

# --- STREAMLIT UI SETUP ---
st.set_page_config(page_title="ReAmbition Copy Auditor", page_icon="🧠")
st.title("🧠 Mindset & Authenticity Copy Auditor")
st.markdown("Enter your copy below to check for psychological friction, status-thumping, and salesy fluff.")

user_text = st.text_area("Enter your text here: ", placeholder="Type or paste your copy here")

if st.button("Analyze Copy"):
    if user_text.strip() == "":
        st.warning("Please enter some text first.")
    else:
        # Using TextBlob
        blob = TextBlob(user_text)
        polarity = round(blob.sentiment.polarity, 2)

        # Using VADER - Initialize the module
        vader = SentimentIntensityAnalyzer()
        scores = vader.polarity_scores(user_text)

        #extract the scores
        neg_score = round(scores['neg']*100,1)
        pos_score = round(scores['pos']*100,1)
        neu_score = round(scores['neu']*100,1)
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

        # Number of Passive Verbs
        weak_verbs = ['is', 'was', 'were', 'be', 'being', 'been', 'am', 'are', 'seems', 'appears', 'feels', 'maybe']
        weak_count =sum(1 for word in words if word in weak_verbs)
        is_passive = weak_count /len(words) > 0.2 if len(words)>0 else False

        # Number of Friction Words
        friction_words = ['hard', 'difficult', 'try', 'struggle', 'fail', 'but', 'problem', 'tough', 'issue', 'stuck']
        friction_count = sum(1 for word in friction_words if word in words)

        # Number of Authority Words
        authority_words = ['should', 'must', 'need', 'have to', 'ought']
        authority_count = sum(1 for word in words if word in authority_words)

        # Number of Fluff Words - Nominalization Density
        fluff_words = [
            'optimization', 'utilization', 'innovation', 'synergy', 'methodology',
            'implementation', 'facilitation', 'revolutionary', 'game-changer',
            'cutting-edge', 'world-class', 'solution', 'alignment', 'maximization', 'evolution', 'transformation'
        ]
        fluff_count = sum(1 for word in words if word in fluff_words)
        fluff_density = (fluff_count / word_count) > 0.08 if word_count > 0 else False

        # Number of Overpromise Words
        overpromise_words = [
            'guaranteed', 'absolute', 'perfect', 'flawless', 'proven',
            'instant', 'overnight', 'effortless', '100%', 'fail-proof',
            'ultimate', 'secret', 'miracle', 'unbeatable', 'totally'
        ]
        overpromise_count= sum(1 for word in words if word in overpromise_words)

        # Number of Urgency Words
        urgency_fluff = [
            'urgent', 'act-now','act now', 'limited-time', 'limited time', 'last-chance', 'last chance', 'don-t-miss',
            'exclusive', 'once-in-a-lifetime', 'once in a lifetime', 'limited-stock', 'limited stock', 'offer expires'
        ]
        urgency_count= sum(1 for phrase in urgency_fluff if phrase in user_text.lower())

        # Number of Status Claims - Density
        status_fluff = [
            'world-class', 'world class', 'premier', 'leading', 'elite', 'gold-standard',
            'superior', 'unrivaled', 'best-in-class', 'best in class', 'prestigious', 'expert-led','number 1, first-class', 'first class'
        ]
        status_count = sum(1 for phrase in status_fluff if phrase in user_text.lower())
        status_density = (status_count / word_count) > 0.05 if word_count > 0 else False

        # is overly salesy flag
        is_salesy = status_density or overpromise_count > 0 or urgency_count > 1
        # create a list to hold extra tips
        extra_tips= []

        #setup the response
        if is_mixed:
            vibe = 'High Contrast'
            suggestion = "You are balancing heavy pain with heavy pleasure."
            extra_tips.append("⚠️PRO TIP: High contrast detected! You're using a lot of 'Pain' and 'Pleasure' words. "
                              "Ensure your transition from the problem to the solution feels smooth, not jarring.")

        elif is_salesy:
            vibe = 'Salesy / High Pressure'
            suggestion = "This copy triggers 'marketing alarms.' Look at the tips below to ground it in authenticity."

        elif is_hype:
            vibe = 'High Intensity / Hype'
            suggestion = "This is high intensity copy."
            extra_tips.append("⚠️PRO TIP: This is hitting the 'Hype' zone. "
                              "Make sure this much intensity doesn't sacrifice grounded authenticity.")

        elif is_neutral_trap:
            vibe = 'Too Factual / Boring'
            suggestion = "Your copy is extremely factual and lacks engagement energy"
            extra_tips.append("⚠️PRO TIP: This copy is over 90% neutral. It's 'safe,' but safe is often boring. "
                              "Don't be afraid to take a stand to build authenticity.")

        elif compound_score >= 0.05:
            vibe= 'Positive'
            suggestion = 'Great Energy! Your score is positive. Try adding a strong call to action.'

        elif compound_score <= -0.05:
            vibe = 'Negative'
            suggestion = "This feels a bit Heavy! Try switching out some 'friction' words."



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

        # Check Authority
        if authority_count > 1:
            extra_tips.append("⚠️ PRO TIP: Resistance Alert! Commands like 'should' or 'need' can make a reader defensive. Try inviting them instead.")

        # Check for Salesy fluff talk
        if fluff_density:
            extra_tips.append("⚠️ PRO TIP: Fluff Alert! You're using 'nominalizations' (frozen verbs like 'utilization'). "
                              "These make copy feel salesy, corporate and heavy. "
                              "Try turning these back into active verbs to build real connection.")

        if status_density:
            extra_tips.append("⚠️ PRO TIP: Status Alert! Terms like 'world-class' or 'leading' can sound like empty corporate noise. "
                              "Try replacing status-talk with a specific result you've achieved.")

        if urgency_count > 1:
            extra_tips.append("⚠️ PRO TIP: Urgency Check! You're using high-pressure language. "
                              "Ensure the deadline or scarcity is authentic; fake urgency is the quickest way to lose a modern audience.")

        if overpromise_count > 0:
            extra_tips.append("⚠️ PRO TIP: Trust Alert! Words like 'guaranteed' or 'instant' trigger skepticism. "
                              "Focus on the process and the progress rather than promising 'perfect' results.")


        # print(f'Overall Vibe: {vibe}')
        # print(f'Breakdown: {neg_score}% Negative | {pos_score}% Positive')
        # print(f'Suggested Action: {suggestion}')
        #
        # for tip in extra_tips:
        #     print(tip)
        #
        # print(scores)

        # --- STREAMLIT OUTPUT DISPLAY ---
        st.divider()

        # Header Results
        st.subheader(f"Overall Vibe: {vibe}")
        st.write(f"**Suggested Action:** {suggestion}")

        # Displaying Metrics
        col1, col2, col3 = st.columns(3)
        col1.metric("Positivity", f"{pos_score}%")
        col2.metric("Negativity", f"{neg_score}%")
        col3.metric("Neutrality", f"{neu_score}%")

        # Display Tips
        if extra_tips:
            st.markdown("### 💡 Coaching Insights")
            for tip in extra_tips:
                st.info(tip)

        # Display raw scores in an expander for debugging
        with st.expander("View Raw Technical Scores"):
            st.write(f"TextBlob Polarity: {polarity}")
            st.write(scores)

#TODO - See if we can catch the actual words they used in the response for salesy talk
#TODO - Look at maybe creating a CSV for the phrases