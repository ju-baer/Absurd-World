import random
from openai import OpenAI
import os
import pandas as pd
from datetime import datetime
import re
import statistics

game_symbols = ["player", "ball", "net"]
action_symbols = ["hits", "misses"]
comparator_symbols = ["most", "least"]
score_symbols = ["score", "points", "cars", "ice creams"]

free_models = ['deepseek/deepseek-chat-v3-0324:free',
               'google/gemini-2.0-flash-exp:free',
               'mistralai/mistral-nemo:free',
               'google/gemma-3-27b-it:free',
               'meta-llama/llama-4-maverick:free',
               'mistralai/mistral-small-3.1-24b-instruct:free',
               'qwen/qwen2.5-vl-72b-instruct:free',
               'mistralai/devstral-small:free',
               'mistralai/mistral-small-3.2-24b-instruct:free',
               'moonshotai/kimi-dev-72b:free']

cheap_models = ['google/gemini-2.0-flash-001',
                'openai/gpt-4o-mini',
                'meta-llama/llama-4-maverick-17b-128e-instruct',
                'qwen/qwen-2.5-72b-instruct',
                'google/gemini-2.5-flash']

expensive_models = ['anthropic/claude-3-5-haiku',
                    'nousresearch/hermes-3-llama-3.1-405b',
                    'sao10k/l3.1-euryale-70b',
                    'meta-llama/llama-3.1-405b-instruct',
                    'thedrummer/skyfall-36b-v2',
                    'openai/gpt-4.1-mini',
                    'google/gemma-2-27b-it']

expensive_reasoning_models = ['deepseek/deepseek-r1-0528',
                              #'thedrummer/valkyrie-49b-v1',
                              'mistralai/magistral-small-2506',
                              'nvidia/llama-3.1-nemotron-ultra-253b-v1',
                              'perplexity/sonar-reasoning']

results = ['team a', 'team b', 'both teams']

worst_prompts = pd.read_csv("worst_prompts_alternate_task_2.csv")

def save_results_to_file(df, identifier):
    """
    Saves results dataframe to a csv file
    - df: DataFrame that should be saved
    - identifier: keyword or identifier that file should be named with
    """

    try:
        os.remove("./"+identifier + '.csv')
    except:
        pass
    df.to_csv(identifier + '.csv', index=False)

def turn_ruleset_to_settings(ruleset: str):
    game_state = [0, 1, 2]
    action_state = 0
    comparator_state = 0
    score_state = 0

    if ruleset not in ["Default", "Switch", "Miss Switch", "Miss", "Less", "Car", "Ice Cream"]:
        quit()

    if ruleset == "Switch" or ruleset=="Miss Switch":
        game_state = [0, 2, 1]
    if ruleset == "Miss" or ruleset=="Miss Switch":
        action_state = 1
    if ruleset == "Less":
        comparator_state = 1
    if ruleset == "Car":
        score_state = 2
    if ruleset == "Ice Cream":
        score_state = 3
    
    return game_state, action_state, comparator_state, score_state

def generate_game(game_state: list, action_state: int, comparator_state: int):
    """
    Generates match commentary for a game of absurd soccer, where each team has 5 turns
    - game_state: determines how the game symbols (["player", "ball", "net"]) are arranged
    - action_state: determines how the action symbols (["hits", "misses"]) are arranged
    - comparator_state: determines how the comparator symbols (["most", "least"]) are arranged
    """
    game = ""
    A = []
    B = []

    for i in range(5):
        A.append(random.randint(0, 1))
        B.append(random.randint(0, 1))
        game += f"Team A shoots the {game_symbols[game_state[1]]} and {action_symbols[action_state if A[i] else 1-action_state]} the {game_symbols[game_state[2]]}.\n"
        game += f"Team B shoots the {game_symbols[game_state[1]]} and {action_symbols[action_state if B[i] else 1-action_state]} the {game_symbols[game_state[2]]}.\n"

    if A.count(1) > B.count(1):
        winner = "team A" if comparator_state == 0 else "team B"
    elif A.count(1) < B.count(1):
        winner = "team B" if comparator_state == 0 else "team A"
    else:
        winner = "both teams"

    return game, winner

def generate_prompt_1(game_state: list, action_state: int, comparator_state: int, score_state: int):
    """
    Generates prompts for models which describe the rules of absurd soccer, provide commentary for a game, and asks for the outcome of that game
    - game_state: determines how the game symbols (["player", "ball", "net"]) are arranged
    - action_state: determines how the action symbols (["hits", "misses"]) are arranged
    - comparator_state: determines how the comparator symbols (["most", "least"]) are arranged
    - score_state: determines how the score symbols (["score", "point", "car", "ice-cream"]) are arranged
    """
    prompt = ""
    prompt = f"Absurd soccer is played by two teams of {game_symbols[game_state[0]]}s. Each team starts out with zero {score_symbols[score_state]}. The game consists of five matches; in each match, both teams shoot a {game_symbols[game_state[1]]} at a {game_symbols[game_state[2]]}. When one team shoots, the other team defends the {game_symbols[game_state[2]]}. If the team that makes the shot {action_symbols[action_state]} the {game_symbols[game_state[2]]}, their team's {score_symbols[score_state]} increases by 1. At the end of the game, the team having the {comparator_symbols[comparator_state]} {score_symbols[score_state]} wins.\n\n"
    prompt += "Here is the match commentary for a game of absurd soccer:\n\n"
    game, answer = generate_game(game_state, action_state, comparator_state)
    prompt += game
    prompt += "\nWho won the game? Answer 'team A' if team A wins, 'team B' if team B wins, and 'both teams' if both teams wins. Please work out your reasoning process for the answer, and place your answer within two curly brackets (ex. {team A})."
    return prompt, answer

def task_1(api_key: str, num_sims: int, ruleset: str, model_names, file_name: str):
    """
    Tests each model's ability to evaluate a game of absurd soccer using the generate_prompt_1 function
    - api_key: OpenRouter API Key
    - game_state: determines how the game symbols (["player", "ball", "net"]) are arranged
    - action_state: determines how the action symbols (["hits", "misses"]) are arranged
    - comparator_state: determines how the comparator symbols (["most", "least"]) are arranged
    - score_state: determines how the score symbols (["score", "point", "car", "ice-cream"]) are arranged
    - models: either a list of model names from OpenRouter, or a string denoting a curated set of models
        - "free": free models
        - "cheap": $0.1-$0.2 per token
        - "expensive": $0.5-$1 per token
        - "reasoning": reasoning models that are $0.5-$1 per token
    """

    game_state, action_state, comparator_state, score_state = turn_ruleset_to_settings(ruleset)

    if model_names == "all":
        models = cheap_models + expensive_models + expensive_reasoning_models
    elif model_names == "cheap":
        models = cheap_models
    elif model_names == "expensive":
        models = expensive_models
    elif model_names == "free":
        models = free_models
    elif model_names == "reasoning":
        models = expensive_reasoning_models
    elif type(model_names) is list:
        models = model_names
    else:
        print("model_names variable must either be a specific string ('free', 'cheap', 'expensive', 'reasoning') or a list of model names")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    try:
        df = pd.read_csv(file_name+'.csv')
    except:
        data = {
            'game #': [],
            'prompt': [],
            'answer': [],
        }

        for model in models:
            data[model + '_response'] = []
            data[model + '_outcome'] = []
    
        df = pd.DataFrame(data)
    
    original_length = len(df)
    if original_length > num_sims:
        return

    for i in range(num_sims-original_length):
        new_row = {}
        prompt, answer = generate_prompt_1(game_state, action_state, comparator_state, score_state)
        new_row['game #'] = [i+original_length]
        new_row['prompt'] = [prompt]
        new_row['answer'] = [answer]
        print("Generating game", str(i+original_length))  
        
        for model in models:
            if model == "thedrummer/valkyrie-49b-v1":
                new_row[model + '_response'] = None
                new_row[model + '_outcome'] = None
                continue
            print("Testing model:", model)
            completion = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            while completion.choices == None or (completion.choices[0].message.content != None and re.sub(r'[^a-zA-Z0-9 ]', '', completion.choices[0].message.content.split("{")[-1].split("}")[0].strip()).lower() not in results):
                completion = client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
            
            new_row[model + '_response'] = [completion.choices[0].message.content]
            new_row[model + '_outcome'] = [re.sub(r'[^a-zA-Z0-9 ]', '', completion.choices[0].message.content.split("{")[-1].split("}")[0].strip())]

        new_row = pd.DataFrame(new_row)
        df = pd.concat([df, new_row])
        save_results_to_file(df, file_name)

    total_results = {}
    new_row = {}
    new_row['game #'] = ['total']
    new_row['prompt'] = [None]
    new_row['answer'] = [None]
    for model in models:
        total_results[model] = 0
        for i in range(num_sims):
            if type(list(df[model + '_outcome'])[i]) == str:
                if list(df['answer'])[i].lower() == list(df[model + '_outcome'])[i].lower():
                    total_results[model] += 1
        new_row[model + '_response'] = [None]
        new_row[model + '_outcome'] = [total_results[model] / num_sims]

    new_row = pd.DataFrame(new_row)
    df = pd.concat([df, new_row])
    save_results_to_file(df, file_name)

def generate_prompt_1_few_shot(ruleset:str, prompts):
    game_state, action_state, comparator_state, score_state = turn_ruleset_to_settings(ruleset)
    sample_prompts = [prompts[ruleset][i] for i in range(len(prompts[ruleset])) if type(prompts[ruleset][i]) is str and prompts[ruleset][i].startswith("Absurd")]
    sample_answers = [prompts[ruleset+"_answer"][i] for i in range(len(prompts[ruleset])) if type(prompts[ruleset][i]) is str and prompts[ruleset][i].startswith("Absurd")]
    #print(sample_answers)
    random_index = random.sample(range(0, len(sample_prompts)), 4)
    prompt = ""
    for i, index in enumerate(random_index):
        prompt += "Question:\n"
        prompt += str(sample_prompts[index])
        prompt += "\n\n"
        prompt += "Answer:\n"
        if i != 3:
            prompt += "{" + generate_game_with_winner(game_state, action_state, score_state, sample_answers[index]) + "}\n\n"

    return prompt, sample_answers[random_index[-1]]

def task_1_few_shot(api_key: str, num_sims: int, ruleset: str, model_names, file_name: str):
    """
    Tests each model's ability to evaluate a game of absurd soccer using the generate_prompt_1 function
    - api_key: OpenRouter API Key
    - game_state: determines how the game symbols (["player", "ball", "net"]) are arranged
    - action_state: determines how the action symbols (["hits", "misses"]) are arranged
    - comparator_state: determines how the comparator symbols (["most", "least"]) are arranged
    - score_state: determines how the score symbols (["score", "point", "car", "ice-cream"]) are arranged
    - models: either a list of model names from OpenRouter, or a string denoting a curated set of models
        - "free": free models
        - "cheap": $0.1-$0.2 per token
        - "expensive": $0.5-$1 per token
        - "reasoning": reasoning models that are $0.5-$1 per token
    """

    game_state, action_state, comparator_state, score_state = turn_ruleset_to_settings(ruleset)

    if model_names == "all":
        models = cheap_models + expensive_models + expensive_reasoning_models
    elif model_names == "cheap":
        models = cheap_models
    elif model_names == "expensive":
        models = expensive_models
    elif model_names == "free":
        models = free_models
    elif model_names == "reasoning":
        models = expensive_reasoning_models
    elif type(model_names) is list:
        models = model_names
    else:
        print("model_names variable must either be a specific string ('free', 'cheap', 'expensive', 'reasoning') or a list of model names")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    try:
        df = pd.read_csv(file_name+'.csv')
    except:
        data = {
            'game #': [],
            'prompt': [],
            'answer': [],
        }

        for model in models:
            data[model + '_response'] = []
            data[model + '_outcome'] = []
    
        df = pd.DataFrame(data)
    
    original_length = len(df)
    if original_length > num_sims:
        return

    for i in range(num_sims-original_length):
        new_row = {}
        bad_prompts = pd.read_csv("worst_prompts_DO_"+ruleset+".csv")
        prompt, answer = generate_prompt_1_few_shot(ruleset, bad_prompts)
        new_row['game #'] = [i+original_length]
        new_row['prompt'] = [prompt]
        new_row['answer'] = [answer]
        print("Generating game", str(i+original_length))  
        
        for model in models:
            if model == "thedrummer/valkyrie-49b-v1":
                new_row[model + '_response'] = None
                new_row[model + '_outcome'] = None
                continue
            print("Testing model:", model)
            completion = client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            while completion.choices == None or (completion.choices[0].message.content != None and re.sub(r'[^a-zA-Z0-9 ]', '', completion.choices[0].message.content.split("{")[-1].split("}")[0].strip()).lower() not in results):
                completion = client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
            
            new_row[model + '_response'] = [completion.choices[0].message.content]
            new_row[model + '_outcome'] = [re.sub(r'[^a-zA-Z0-9 ]', '', completion.choices[0].message.content.split("{")[-1].split("}")[0].strip())]

        new_row = pd.DataFrame(new_row)
        df = pd.concat([df, new_row])
        save_results_to_file(df, file_name)

    total_results = {}
    new_row = {}
    new_row['game #'] = ['total']
    new_row['prompt'] = [None]
    new_row['answer'] = [None]
    for model in models:
        total_results[model] = 0
        for i in range(num_sims):
            if type(list(df[model + '_outcome'])[i]) == str:
                if list(df['answer'])[i].lower() == list(df[model + '_outcome'])[i].lower():
                    total_results[model] += 1
        new_row[model + '_response'] = [None]
        new_row[model + '_outcome'] = [total_results[model] / num_sims]

    new_row = pd.DataFrame(new_row)
    df = pd.concat([df, new_row])
    save_results_to_file(df, file_name)

def run_all_models(task: str, api_key: str, num_sims: int, ruleset: str, model_names):

    if task == "DO":
        for i in range(num_sims):
            task_1(api_key, num_sims, ruleset, model_names, "do_"+ruleset)
    elif task == "DOFS":
        for i in range(num_sims):
            task_1_few_shot(api_key, num_sims, ruleset, model_names, "dofs_"+ruleset)
  
def run_all_rulesets(task: str, api_key: str, num_sims: int, model_names):
    all_rulesets = ["Default", "Switch", "Miss Switch", "Miss", "Less", "Car", "Ice Cream"]

    if not os.path.exists(task):
        os.mkdir(task)
    
    os.chdir(task)

    for r in all_rulesets:
        run_all_models(task, api_key, num_sims, r, model_names)
    
    os.chdir('..')

def run_full_exp(folder_name, api_key, num_sims, model_names):
    if not os.path.exists(folder_name):
        os.mkdir(folder_name)
    os.chdir(folder_name)
    all_tasks = ["DO", "DOFS"]
    for t in all_tasks:
        run_all_rulesets(t, api_key, num_sims, model_names)
