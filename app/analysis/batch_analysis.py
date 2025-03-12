import json

from app.df_utils import (read_json_convert_to_df, save_and_encode_json)
from section_two import (generate_section_two)

with open('202503_student_assessment_report/input_data_batch.json', 'r') as file:
    batch_input_json = json.load(file)

df = read_json_convert_to_df(batch_input_json)

section_two_dict = generate_section_two(df)

output_dict = {
    "section_two": section_two_dict
}

save_and_encode_json(output_dict, "test_output_batch.json")