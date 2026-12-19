from backend.nlp.pipeline import process_news

news = "A fire at the Apple factory in California disrupted production."

result = process_news(news)

print("Pipeline Output:")
print(result)

