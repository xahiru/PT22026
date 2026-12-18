# SmartLib ML contribution — baseline v1

## Dataset and task

David Bamman and Noah A. Smith's CMU Book Summary Dataset contains 16,559 English Wikipedia plot summaries from a 2012 snapshot, aligned with Freebase metadata. CMU links the Creative Commons Attribution-ShareAlike 3.0 US license. This project filters and vectorizes the corpus for supervised genre classification. The training TSV obtained from the Kaggle mirror had the same SHA-256 as CMU's original TSV. [CMU dataset and citation](https://www.cs.cmu.edu/~dbamman/booksummaries.html) · [License](https://creativecommons.org/licenses/by-sa/3.0/us/) · [Mirror](https://www.kaggle.com/datasets/ymaricar/cmu-book-summary-dataset)

Each row contains Wikipedia ID, Freebase ID, title, author, publication date, JSON genre tags, and plot summary. All rows had a title and summary. Genre was missing on 3,718 rows, author on 2,382, and publication date on 5,610. Only the title and summary enter the classifier.

The task guide calls for one output per book. I chose six frequent, recognizable genre tags and kept their original spelling. A book qualified if exactly one of these tags appeared in its metadata. Other tags such as Fiction could coexist with the selected genre. This excluded 9,593 books with zero target tags, including the unlabeled books, and 1,134 with multiple target tags. This choice limits the scope to books with an unambiguous target among these six classes.

Before splitting, the trainer removed 79 further candidates with a repeated Wikipedia ID, normalized title, or matching first 40 normalized summary words. Title matching ignores case, punctuation and a trailing parenthetical qualifier. This conservative rule can discard unrelated books with identical titles. Alternate titles with rewritten summaries and related books in the same series can still cross the split.

## Model and evaluation

The trainer joined title and summary, collapsed whitespace, and made a stratified 80/20 split with seed 42. It fitted the vectorizer and classifier on the 4,602 training books. TF-IDF downweights words that occur across many books. It uses lowercase English words and word pairs, English stop-word removal, logarithmic term frequency, and up to 10,000 features. Logistic regression learns a weight per feature and genre. The baseline uses inverse-frequency class weights, L2 regularization, C=1, and up to 1,000 iterations. The saved Joblib pipeline includes both fitted steps.

| Source label | Train | Test | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Science Fiction | 1,686 | 422 | .899 | .841 | .869 |
| Fantasy | 1,232 | 308 | .841 | .821 | .831 |
| Mystery | 890 | 222 | .827 | .842 | .835 |
| Historical novel | 419 | 105 | .675 | .771 | .720 |
| Horror | 188 | 47 | .609 | .596 | .602 |
| Romance novel | 187 | 47 | .460 | .617 | .527 |
| Macro average | | | .718 | .748 | .731 |
| Weighted average | | | .819 | .811 | .814 |

Accuracy was 81.06% across 1,151 test books. Always guessing Science Fiction, the largest training class, would score 36.66%. The macro average gives each genre equal weight. Its lower F1 reflects weaker results on smaller classes. The classifier identified 355 of 422 Science Fiction books, with 29 assigned to Fantasy. Of 63 books predicted as Romance novel, only 29 carried that target label. Nine of the 47 Horror books were assigned to Mystery. [Full metrics and source tag frequencies](evaluation.json)

![Held-out confusion matrix showing actual genres by row and predicted genres by column](confusion_matrix.png)

## Deployment and limits

The FastAPI process loads the saved model once at startup and returns the highest-scoring label for each valid request. Every input receives one of the six labels while the service is ready. Out-of-scope books, mixed genres, non-English text, and short catalogue blurbs need separate evaluation. These scores come from one split of historical plot summaries. Reliability on current SmartLib entries and calibration of the returned confidence are unknown.

The service was exercised over local HTTP. Tests cover the saved pipeline, validation, missing model, preprocessing, and evaluation counts. Docker Desktop built the image and reported the running container as healthy. The published HTTP endpoint classified the Orbital Rescue example as Science Fiction with a score of 0.599. The React–Spring Boot–ML path still requires the team's integration environment. [API contract, Docker and reproduction commands](../README.md)
