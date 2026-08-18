import pandas as pd
import numpy as np
import random
import os

def generate_synthetic_data(n_samples=5000):
    print(f"Generating {n_samples} synthetic articles...")
    
    # 1. Base Vocabulary & Entities
    politicians = ["President Smith", "Senator Jones", "The Prime Minister", "Governor Davis", "Mayor Wilson", "The Secretary of State", "A prominent lawmaker", "The former President"]
    agencies = ["the CIA", "the FBI", "the NSA", "the CDC", "the WHO", "the EPA", "MI6", "Interpol"]
    companies = ["MegaCorp", "TechGiant", "BankUnited", "AeroGlobal", "PharmaCare", "CryptoPro"]
    locations = ["Washington", "London", "Area 51", "the UN headquarters", "Silicon Valley", "Wall Street", "secret underground bunkers", "the capital"]
    
    scary_words = ["SHOCKING", "BANNED", "SECRET", "EXPOSED", "CENSORED", "HIDDEN", "DESTROY", "TERRIFYING", "COVERUP", "ILLEGAL"]
    
    # 2. Fake News Templates
    fake_templates = [
        "{scary_word}! {politician} was just caught handing classified documents to {agency} operatives inside {location}. They don't want you to see this video!",
        "Doctors are furious after {company} leaked the cure for aging, but {agency} is trying to keep it {scary_word}. Click here for the full story.",
        "{politician} is not human. New footage from {location} proves that the elite are replaced by clones. This is 100% {scary_word}.",
        "The economy is going to crash tomorrow! {company} insiders are selling everything. {scary_word} files prove that {politician} orchestrated this.",
        "A whistleblower from {agency} just {scary_word} the truth about the water supply. It contains mind-control chips designed by {company}.",
        "BREAKING: {politician} arrested in {location} after {agency} raid! Mainstream media is silent! #Truth #Awakening",
        "Millions of people will be forced to give their homes to {company} under a new law passed secretly by {politician}.",
        "{scary_word}: The moon landing was filmed in {location} by {agency}. Here are the leaked photos that change history.",
        "Drink this one simple ingredient every morning and never get sick again. {company} hates this trick!",
        "Alien artifacts found by {agency} under {location}. {politician} signs executive order to keep it {scary_word}."
    ]
    
    # 3. Real News Templates
    real_templates = [
        "In a recent press conference at {location}, {politician} announced a new bipartisan infrastructure bill aimed at repairing highways and bridges.",
        "The stock market saw marginal gains today as {company} released its quarterly earnings report showing a 4% increase in revenue.",
        "Scientists in a global consortium published peer-reviewed findings regarding climate shifts globally.",
        "{agency} released a new statement today detailing their ongoing cybersecurity initiatives to protect public infrastructure.",
        "Voters head to the polls today to decide key local elections. {politician} urged citizens to participate in the democratic process.",
        "A new study by researchers highlights the importance of regular exercise and a balanced diet for long-term cardiovascular health.",
        "Following international trade discussions in {location}, a new agreement regarding tariffs has been drafted.",
        "The city council approved the budget for the upcoming fiscal year, allocating more funds to public schools and parks.",
        "{company} announced a new line of consumer electronics, focusing on energy efficiency and sustainable materials.",
        "Local weather authorities have issued a severe storm warning for the coastal region, advising residents to stay indoors."
    ]
    
    data = []
    
    def generate_article(is_fake):
        templates = fake_templates if is_fake else real_templates
        
        # Pick 2-4 sentences to make the "article" body
        num_sentences = random.randint(2, 4)
        body = []
        for _ in range(num_sentences):
            template = random.choice(templates)
            # Fill templates
            sentence = template.format(
                politician=random.choice(politicians),
                agency=random.choice(agencies),
                company=random.choice(companies),
                location=random.choice(locations),
                scary_word=random.choice(scary_words) if is_fake else ""
            )
            body.append(sentence)
            
        return " ".join(body)

    # Generate balanced dataset
    half = n_samples // 2
    for _ in range(half):
        data.append({"text": generate_article(is_fake=True), "label": "FAKE"})
    for _ in range(half):
        data.append({"text": generate_article(is_fake=False), "label": "REAL"})
        
    df = pd.DataFrame(data)
    
    # Shuffle dataset
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Save
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/synthetic_news.csv", index=False)
    print(f"[OK] Generated dataset shape: {df.shape}")
    print(f"[OK] Saved to: data/synthetic_news.csv")
    print(df['label'].value_counts())

if __name__ == "__main__":
    generate_synthetic_data()
