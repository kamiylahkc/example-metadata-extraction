# Comparing Five LLM-Based Approaches for OCR Catalog Metadata Extraction

## Abstract
This work evaluated five Large Language Model based approaches for extracting bibliographic metadata from the [Directory of Open Access Books (DOAB) Metadata Extraction Dataset](https://huggingface.co/datasets/biglam/doab-metadata-extraction). We compare a simple prompting strategy using [Mistral-Small-24B-Instruct-2501](https://huggingface.co/mistralai/Mistral-Small-24B-Instruct-2501), GPT-5 and [Magistral Medium 1.2](https://docs.mistral.ai/models/magistral-medium-1-2-25-09), a Chain-of-Thought (CoT) prompting strategy using [Qwen2.5-32B-Instruct](https://huggingface.co/Qwen/Qwen2.5-32B-Instruct), and a GPT-4.1 model fine-tuned on examples from the Library of Congress' digitized books collection.

To better simulate real-world GLAM conditions, each approach was tested on plaintext obtained via OCR, rather than relying on the structured page text. A post-processing normalization pipeline was added to improve the outputs alignment with cataloging standards.

Each method is evaluated using accuracy (pre- and post-normalization), cosine similarity and Levenshtein similarity, where applicable, across core bibliographic elements such as main title, subtitle, published date and publisher agent. The results demonstrate trade-offs between prompt complexity, model capability and fine-tuning performance. Simple prompts on well-performing models gave strong baseline performance, while fine-tuning results gave the greatest improvement in metrics. The CoT approach offered incremental gains.


## Motivation

Currently, there are very few exploring how LLMs can be used to support metadata extraction workflows in the GLAM (Galleries, Libraries, Archives and Museums) sector with even fewer available datasets and benchmarks to compare this exploration to. Metadata is critical for both the discoverability and the preservation of digital works. The task of manual metadata extraction is laborious and time-consuming, particularly given the vast number of works relative to the number of experience catalogers.

Traditional extraction methods that rely on rule-based approaches such as regular expression (REGEX) for pattern matching often fail over time and struggle to handle irregularities or inconsistencies in bibliographic information. These issues highlight the need for more robust and adaptable solutions that maintain and improve accuracy and adhere to cataloging guidelines.

Raw outputs from LLMs repeatedly fail to adhere to strict cataloging standards, which we also encountered during our experiments. As such, a post-normalization step was added to transform the raw outputs into our desire format, namely BIBFRAME format.

Lastly, there is often a shortage of complete and openly accessible dataset suitable for testing metadata extraction methods. Plaintext in particular is a vital input for this task, yet it is not frequently provided alongside catalog records. As a result, researchers in the industry are forced to work with incomplete data. To better simulate the challenges face by FLAM institutions, we tested each of these approaches on plaintext gathered through Optical Character Recognition (OCR) rather than relying on the structured page text available in the dataset. This adds a layer of complexity as OCR data is often noisy and irregular.


## Dataset Description

The dataset card containing information about the DOAB metadata extraction dataset can be found [here](https://huggingface.co/datasets/biglam/doab-metadata-extraction).

The original dataset was first filtered to include only commercially usable books, resulting in 6,400 items. These books were then arbitrarily divided into training, validation and test sets following a standard 70:20:10 ratio. Finally, a representative random sample of 362 books was selected from the test split to evaluate each extraction method.

A primary goal of this experiment was to benchmark metadata extraction performance using OCR-generated text. To start, we applied each method to text extracted using a relatively lightweight OCR model. The original dataset included image data for the first 4-7 pages of each book, which we used as input for the OCR process. We employed [Docling](https://docling-project.github.io/docling/) for this task, and processing the 362 sampled books took approximately six hours to complete.

### Targetted Metadata Fields

Based on our previous work and the metadata available in the DOAB dataset, we targeted the following fields:
- Title (string): main title of the work
- Subtitle (string, nullable): subtitle if present
- Publisher (string): publisher name
- Publication_year (string): year of publication

It is worth emphasizing that only books available for commercial use were included in our work. Notably, all of the usable books lacked author and editor information, even though we had intended to target these fields as part of our evaluation of extraction methods.

It would have also been valuable to target the subject field, however the dataset creator had standardized all subject representation into a single format without documenting how this mapping was done. As a result, we could not determine which subjects originally followed LCSH, BISAC or free-form keyword conventions, making it impossible to reliably recover the original subject headings. As in our previous work, our pipelines were designed to work with valid LCSH entries only.


## Methods

We evaluated five Large Language Model-based approaches for extracting bibliographic metadata from the DOAB dataset. Our foal was to compare the performance of simple prompting, CoT prompting and fine-tuning strategies across multiple models, while accounting for the challenges of OCR-generated plaintext and alignment with cataloging guidelines. The methods were designed to extract key metadata elements and were evaluated both before and after applying a normalization step to standardize the outputs.

### Simple Prompt

The first approach involved using a simple prompt to benchmark and assess the capabilities of different high-performing LLMs. The prompt included the Docling OCR plaintext extracted from the first few pages of each book, along with a JSON schema describing the desired structured output containing the targeted metadata fields. This prompt was tested using Mistral-Small-24B-Instruct-2501, GPT-5 and Magistral Medium 1.2.

### CoT Prompt

The Chain-of-Thought prompt involved breakdown down the task of extracting metadata into a sequence of logical steps within a single prompt. It instructed the model to act as an expert librarian and provided step-by-step guidance to first locate key information and then structure the output accordingly. Like the simple prompt, it took as input the Docling OCR plaintext and a JSON schema defining the desired structured metadata fields.


### Fine-tuning

OpenAI's API was used to fine-tune the GPT-4.1 model. We leveraged the simple prompt as part of the fine-tuning pipeline. The model was trained on 50 records from the Library of Congress' digitized books collection. Each training example comprised the first 3,000 words of plaintext of the book obtained via Google Vision, the simple prompt with JSON formatting instructions, and the corresponding desired output in JSON format containing the targeted metadata fields. The goal of this fine-tuning approach was to train the model to produce outputs that aligned closely with cataloging standards, improving consistency and reliability compared with zero-shot prompting.


#### Post-processing

As mentioned prior, the raw outputs of LLMs frequently fail to adhere to cataloging standards, with the alignment varying depending on the model. To combat this, we added rule-based normalization, specifically for proper names and personal names.


## Metrics

The metrics used to assess and compare the performance of each approach was accuracy, cosine similarity and Levenshtein similarity. For each, we calculated scores before and after the normalization step, however we have included the most relevant metrics for each in this report for brevity.

Accuracy measures the proportion of metadata fields that were correctly extracted compared to the ground truth. It provides a strict and straightforward assessment of overall correctness and allows comparison of raw performance before and after normalization.

Cosine similarity is a measure of semantic meaning and enables us to see how similar in meaning the outputs are to the ground truth, even when they are not an exact match. It is useful particularly when there are minor variations in wording or formatting that do not affect the overall meaning.

Levenshtein similarity measures the character-by-character difference between two strings. This again is useful to see how close the outputs are to following formatting guidelines, and it captures an typographical errors or variations as a result of using potentially noisy OCR plaintext.

The combination of these metrics provide a balanced evaluation, capturing both exact matches through accuracy and partial or near matches through cosine and Levenshtein similarity.

## Results

In total we tested five approaches. The metrics for each metadata field have been broken down into separate tables shown below.

In brief:
- The fine-tuned GPT-4.1 model outperformed the other approaches in almost all cases.
- All models struggled to consistently adhere to the desired cataloging guidelines.
- In every case, the normalization step significantly improved accuracy.
- Across all methods, the lowest-performing metadata field was the publisher name.


#### Main Title Metrics
![alt text](images/main_title_table.png)

#### Subtitle Metrics
![alt text](images/subtitle_table.png)

#### Publisher Name Metrics
![alt text](images/publisher_name_table.png)

#### Publication Year Metrics
![alt text](images/publication_year_table.png)


## Recommendations & Future Work

Based on the results of these experiments, there are several recommendations and next steps for exploring metadata extraction with Large Language Models in GLAM workflows:
- Explore genre and subject classification
    - Incorporating automated subject and genre classification would provide additional value. Appropriate mappings and sources could help overcome the limitations encountered in the DOAB dataset.
- Disambiguate publisher information
    - Publisher names were the most error-prone field, often due to formatting variations. We have already seen promising results when disambiguating contributor names (authors, editors, etc.,) so extending similar techniques to publisher entries may yield significant improvements.
- Extract and evaluate contributor fields
    - Future datasets that include reliable contributor information would allow us to evaluate these approaches on extraction of author and editor metadata, which are critical bibliographic elements missing from the current workflow.
- Extend and diversify fine-tuning
    - The GPT-4.1 model here was fine-tuned on only 50 examples from the Library of Congress' digitized books collection. Increasing both the size and diversity of fine-tuning examples, particularly those with complex publisher information, will likely improve performance for challenging fields.
- Use higher-quality OCR inputs
    - Docling is a relatively lightweight OCR method which introduced some noise and formatting inconsistencies depending on the quality of the image data. Using more capable OCR systems, including those optimized for low-quality scans, are likely to result in higher-quality plaintext.
- Build a more diverse dataset
    - Incorporating books from a wider range of publishers, eras, languages and print qualities would better assess robustness of approaches and improve model generalization.