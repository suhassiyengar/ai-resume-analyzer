import numpy as np
import pandas as pd
import re
import pickle
import os
import warnings
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.multiclass import OneVsRestClassifier
from sklearn.metrics import accuracy_score, classification_report

warnings.filterwarnings('ignore')

csv_path = os.path.join('data', 'kaggle', 'Resume.csv')

try:
    df = pd.read_csv(csv_path)
except FileNotFoundError:
    print(f"Error: File not found at {csv_path}")
    exit()

def clean_resume(resume_text):
    resume_text = re.sub(r'http\S+\s*', ' ', resume_text)
    resume_text = re.sub(r'RT|cc', ' ', resume_text)
    resume_text = re.sub(r'#\S+', '', resume_text)
    resume_text = re.sub(r'@\S+', '  ', resume_text)
    resume_text = re.sub(r'[%s]' % re.escape(r"""!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~"""), ' ', resume_text)
    resume_text = re.sub(r'[^\x00-\x7f]', r' ', resume_text)
    resume_text = re.sub(r'\s+', ' ', resume_text)
    return resume_text

if 'Resume_str' in df.columns:
    text_col = 'Resume_str'
elif 'Resume' in df.columns:
    text_col = 'Resume'
else:
    print("Error: Could not find Resume column")
    exit()

df['cleaned_resume'] = df[text_col].apply(lambda x: clean_resume(x))

le = LabelEncoder()
target_col = 'Category' if 'Category' in df.columns else 'label'
df['Category_Encoded'] = le.fit_transform(df[target_col])

word_vectorizer = TfidfVectorizer(
    sublinear_tf=True,
    stop_words='english',
    max_features=8000,
    ngram_range=(1, 2)
)
word_vectorizer.fit(df['cleaned_resume'].values)
WordFeatures = word_vectorizer.transform(df['cleaned_resume'].values)

X_train, X_test, y_train, y_test = train_test_split(
    WordFeatures, 
    df['Category_Encoded'].values, 
    random_state=42, 
    test_size=0.2
)

clf1 = RandomForestClassifier(n_estimators=200, random_state=42, class_weight='balanced')
clf2 = LogisticRegression(random_state=42, max_iter=1000, class_weight='balanced')
clf3 = SVC(kernel='linear', probability=True, class_weight='balanced', random_state=42)

ensemble = VotingClassifier(
    estimators=[('rf', clf1), ('lr', clf2), ('svm', clf3)],
    voting='soft',
    n_jobs=-1
)

model = OneVsRestClassifier(ensemble)
model.fit(X_train, y_train)

prediction = model.predict(X_test)
print(f"Ensemble Model Accuracy: {accuracy_score(y_test, prediction)*100:.2f}%")
print(classification_report(y_test, prediction))

pickle.dump(model, open('model.pkl', 'wb'))
pickle.dump(word_vectorizer, open('vectorizer.pkl', 'wb'))
pickle.dump(le, open('encoder.pkl', 'wb'))

print("Saved model.pkl, vectorizer.pkl, and encoder.pkl")