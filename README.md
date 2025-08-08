#  Name Parsing Model

This lets you run a spaCy model locally to extract name maps from raw (concatenated) input strings.

## Setup

1. Clone this repo or download the folder.
2. Install the dependencies by running this line in the terminal:
``` bash
pip install -r requirements.txt
nbstripout --install
```
3. Run the following line in your terminal to see how the model works:
 
```
python run_model.py "SMITH JOHN & JANE"
```
Note: You can replace "SMITH JOHN & JANE" with any name string you want to try out. 

## Files in the repo

### Most important files:

- __db_config.py__: It contains the configuration details to help the python scripts connect to the atlantis database using `psycopg-binary`.
- __create_agg_name_map_for_city__: This python script should be run to create joint name maps for each raw identity record. It prompts the user for a `city_id`, joins identity assessments and assessment events to bring together the raw identity record and all the output from the standardizer matching on `event_id`.
- __model-best, model-last__: These are the models (the best/most accurate model and the last model) downloaded from prodigy during training/retraining the model. Currently, the `model-best` is chosen as the final model.
- __output_model__: It contains the final model that is used to create name maps (between `model-best`, `model-last`, `spacy-model`, etc.). It is simply the contents of `model-best` for now. It was used previously as a temporary folder to toggle between using different models before settling on  `model-best`.
- __preprocessing.py__: It contains small proprocessing for the input concatenated name string (removing brakcets, words like 'Et Al', etc.)
- __name_map.py__: It contains the post-processing script that takes the label from the model inference and directly produces a name map in the form of a `jsonb. object`.
- __run_model.py__: It combines the model inference, preprocessing and post processing in one `run` function that converts a concatenated name string into a final name map `.jsonb` object.
- __model_run_on_name_map.py__: It runs the model (including the preprocessing and post-processing steps) on each raw identity record. It prompts the user to enter a `city_id`, checks if a name maps table exists in that city schema (i.e, the table containing raw identities and the output from the standardizer), and if so, runs the model on each record. It outputs the raw identities (labelled as `input`), standardizer outputs (labelled as `output`), and model outputs (labelled as `model_output`) side-by-side for visual inspection.
- __modifying_prodigy_model.ipnyb__: It is a notebook that loads the prodigy downloaded model, adds entity rulers (i.e., rule-based patterns) and outputs it into the `output_model` directory which is then used for final model inference and name map creation.

### Other files:

- spacy-model: It contains the models trained using spaCy directly with the `training_spacy.ipnyb` notebook. It is not currently being used as the output model.
- train.spacy: It contains training data in an unreadable, .spaCy format that is fed into the spaCy model directly to generate the model. It is an output from the `training_spacy.ipnyb` notebook.
- name_maps.jsonl: It contains some unannotated training data taken from identity assessments. It was initally uploaded on prodigy and used to build a base model.
- name_maps2.jsonl: It also contains additional unannotated training data taken from identity assessments. It was used to trial how to append data to the training dataset in prodigy.
- name_maps2_annotated.jsonl: It contains data annotated using prodigy (including labels, entities positions and meta deta). 
- convert_to_spacy_format.ipnyb: It converts training data annotated using prodigy into a readable, pre-spaCy format so we can train it manually with the `training_spacy.ipnyb` notebook. It essentially removes meta deta from prodigy trained formats.
- new-model.zip: It is a zipped version of the prodigy-trained model. It has been unzipped to produce `model-last` and `model-best`.
- output_model.zip: It is a zipped version of the directly-spaCy-trained model that was uploaded on the prodigy cloud for trial purposes to use as a base model.
- training_data.txt: It contains a direct, readable spaCy-compatible form of training data (contains input string, labels, and entity positions, etc.) that is easy to turn into a `.spacy` format for training with spaCy models.
- training_spacy.ipnyb: It contains the notebook that trains a spaCy model from scratch without prodigy. It also contains entity rulers. 
