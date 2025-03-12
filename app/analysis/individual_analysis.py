import json

from app.df_utils import (read_json_convert_to_df, replace_nan_with_none, save_and_encode_json)
from section_one import (generate_section_one)
from section_three import (generate_section_three)



with open('input_data_individual.json', 'r') as file:
    individual_input_json = json.load(file)

df = read_json_convert_to_df(individual_input_json)

section_one_dict = generate_section_one(df)
section_one_dict_clean = replace_nan_with_none(section_one_dict)

section_three_dict = generate_section_three(df)

output_dict = {
    "section_one": section_one_dict_clean,
    "section_three": section_three_dict
}

save_and_encode_json(output_dict, "test_output_individual.json")