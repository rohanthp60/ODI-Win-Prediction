from sklearn.model_selection import KFold, train_test_split



class DatasetLoad:
    def __init__(self, data, to_insert_team_indices=False, runs_prediction=False, k_fold_splits=None):
        self.data = data
        self.to_insert_team_indices = to_insert_team_indices
        self.runs_prediction = runs_prediction
        self.team_to_index = self.get_all_teams_to_index()
        self.k_fold_splits = k_fold_splits

    def is_extra(self, delivery):
        if 'extras' not in delivery:
            return False
        return 'noballs' in delivery['extras'] or 'wides' in delivery['extras']
    

    def process_first_innings(self, data_item, features=None):
        innings = data_item['innings'][0]
        runs = 0
        wickets = 0
        balls = 0
        batters = [{'order': i, 'runs': 0, 'balls': 0} for i in range(2)]
        on_strike = 0
        states = [{
            'runs': runs,
            'wickets': wickets,
            'balls': balls,
            'on_strike': on_strike,
            'batter1_order': batters[0]['order'],
            'batter1_runs': batters[0]['runs'],
            'batter1_balls': batters[0]['balls'],
            'batter2_order': batters[1]['order'],
            'batter2_runs': batters[1]['runs'],
            'batter2_balls': batters[1]['balls'],
        }]

        for over in innings['overs']:
            for delivery in over['deliveries']:
                runs_scored = delivery['runs']['total']
                runs += runs_scored

                wicket_lost = len(delivery.get('wickets', []))
                wickets += wicket_lost
                extra = self.is_extra(delivery)
                balls += 0 if extra else 1

                if wicket_lost > 0:
                    next_order = max(b['order'] for b in batters) + 1
                    batters[on_strike] = {'order': next_order, 'runs': 0, 'balls': 0}
                elif extra:
                    if 'legbyes' in delivery['extras'] or 'byes' in delivery['extras']:
                        on_strike = 1 - on_strike if runs_scored % 2 == 1 else on_strike
                    else:
                        if 'noballs' in delivery['extras']:
                            batters[on_strike]['runs'] += runs_scored - 1
                            batters[on_strike]['balls'] += 1
                        on_strike = 1 - on_strike if runs_scored % 2 == 0 else on_strike
                else:
                    batters[on_strike]['runs'] += runs_scored
                    batters[on_strike]['balls'] += 1
                    on_strike = 1 - on_strike if runs_scored % 2 == 1 else on_strike

                states.append({
                    'runs': runs,
                    'wickets': wickets,
                    'balls': balls,
                    'on_strike': on_strike,
                    'batter1_order': batters[0]['order'],
                    'batter1_runs': batters[0]['runs'],
                    'batter1_balls': batters[0]['balls'],
                    'batter2_order': batters[1]['order'],
                    'batter2_runs': batters[1]['runs'],
                    'batter2_balls': batters[1]['balls'],
                })
        return [{f: s[f] for f in features} for s in states] if features else states

    def process_second_innings(self, data_item, features=None):
        innings = data_item['innings'][1]
        assert 'target' in innings, "Second innings data must contain a target"
        runs = innings['target']['runs']
        wickets = 10
        balls = 300
        batters = [{'order': i, 'runs': 0, 'balls': 0} for i in range(2)]
        on_strike = 0
        states = [{
            'runs': runs, 
            'wickets': wickets, 
            'balls': balls,
            'on_strike': on_strike,
            'batter1_order': batters[0]['order'],
            'batter1_runs': batters[0]['runs'],
            'batter1_balls': batters[0]['balls'],
            'batter2_order': batters[1]['order'],
            'batter2_runs': batters[1]['runs'],
            'batter2_balls': batters[1]['balls'],}]

        for over in innings['overs']:
            for delivery in over['deliveries']:
                runs_scored = delivery['runs']['total']
                runs -= runs_scored

                wicket_lost = len(delivery.get('wickets', []))
                wickets -= wicket_lost
                extra = self.is_extra(delivery)
                balls -= 0 if extra else 1

                if wicket_lost > 0:
                    next_order = max(b['order'] for b in batters) + 1
                    batters[on_strike] = {'order': next_order, 'runs': 0, 'balls': 0}
                elif extra:
                    if 'legbyes' in delivery['extras'] or 'byes' in delivery['extras']:
                        on_strike = 1 - on_strike if runs_scored % 2 == 1 else on_strike
                    else:
                        if 'noballs' in delivery['extras']:
                            batters[on_strike]['runs'] += runs_scored - 1
                            batters[on_strike]['balls'] += 1
                        on_strike = 1 - on_strike if runs_scored % 2 == 0 else on_strike
                else:
                    batters[on_strike]['runs'] += runs_scored
                    batters[on_strike]['balls'] += 1
                    on_strike = 1 - on_strike if runs_scored % 2 == 1 else on_strike

                states.append({ 
                    'runs': runs, 
                    'wickets': wickets, 
                    'balls': balls,
                    'on_strike': on_strike,
                    'batter1_order': batters[0]['order'],
                    'batter1_runs': batters[0]['runs'],
                    'batter1_balls': batters[0]['balls'],
                    'batter2_order': batters[1]['order'],
                    'batter2_runs': batters[1]['runs'],
                    'batter2_balls': batters[1]['balls'],})
            on_strike = 1 - on_strike
        return [{f: s[f] for f in features} for s in states] if features else states

    def insert_labels(self, inning_states, label):
        for state in inning_states:
            state['labels'] = label
        return inning_states

    def insert_first_innings_runs(self, first_innings_states):
        total_runs = first_innings_states[-1]['runs']
        for state in first_innings_states:
            state['labels'] = total_runs
        return first_innings_states

    


    def get_label(self, data_item):
        first_innings_team = data_item['innings'][0]['team']
        winning_team = data_item['info']['outcome']['winner']
        return 1 if first_innings_team == winning_team else 0


    def get_all_teams_to_index(self):
        teams = set()
        for d in self.data:
            for inning in d['innings']:
                teams.add(inning['team'])
        return {team: index for index, team in enumerate(sorted(teams))}

    def num_teams(self):
        return len(self.team_to_index)

    def get_team_index(self, team):
        return self.team_to_index.get(team, -1)

    def insert_team_indices(self, inning_states, batting_team, bowling_team):
        for state in inning_states:
            state['batting_team'] = self.get_team_index(batting_team)
            state['bowling_team'] = self.get_team_index(bowling_team)
        return inning_states

    def process_data(self, features=None):
        first_innings_data, second_innings_data = [], []
        for d in self.data:
            first_innings_states = self.process_first_innings(d, features)
            second_innings_states = self.process_second_innings(d, features)

            label = self.get_label(d)


            second_innings_states = self.insert_labels(second_innings_states, label)

            if self.runs_prediction:
                first_innings_states = self.insert_first_innings_runs(first_innings_states)
            else:
                first_innings_states = self.insert_labels(first_innings_states, label)

            first_inning_batting_team = d['innings'][0]['team']
            second_inning_batting_team = d['innings'][1]['team']

            if self.to_insert_team_indices:
                first_innings_states = self.insert_team_indices(first_innings_states, first_inning_batting_team, second_inning_batting_team)
                second_innings_states = self.insert_team_indices(second_innings_states, second_inning_batting_team, first_inning_batting_team)

            first_innings_data.append(first_innings_states)
            second_innings_data.append(second_innings_states)

        self.key_order = list(first_innings_data[0][0].keys()) if first_innings_data else []
        return first_innings_data, second_innings_data

    def get_train_test_data(self, data):
        train_data, test_data = train_test_split(data, test_size=0.2)
        train_data = [state for match in train_data for state in match]
        test_data = [state for match in test_data for state in match]
        return train_data, test_data

    def kfold_split_indices(self, data, n_splits=5):
        kf = KFold(n_splits=n_splits, shuffle=True, random_state=42)
        offsets = [0]
        for match in data[:-1]:
            offsets.append(offsets[-1] + len(match))
        train_indices, test_indices = [], []
        for train_index, test_index in kf.split(data):
            train_indices.append([offsets[i] + j for i in train_index for j in range(len(data[i]))])
            test_indices.append([offsets[i] + j for i in test_index for j in range(len(data[i]))])

        return list(zip(train_indices, test_indices))

    def get_data_non_sequential(self, train_test_split=False, features=None):
        first_innings_data, second_innings_data = self.process_data(features)

        if train_test_split:
            first_innings_train, first_innings_test = self.get_train_test_data(first_innings_data)
            second_innings_train, second_innings_test = self.get_train_test_data(second_innings_data)

            first_innings_data = {
                'train': first_innings_train,
                'test': first_innings_test
            }
            second_innings_data = {
                'train': second_innings_train,
                'test': second_innings_test
            }
        else:
            if self.k_fold_splits:
                self.first_inning_k_fold_indices = self.kfold_split_indices(first_innings_data)
                self.second_inning_k_fold_indices = self.kfold_split_indices(second_innings_data)
            first_innings_data = [state for match in first_innings_data for state in match]
            second_innings_data = [state for match in second_innings_data for state in match]
            
        return first_innings_data, second_innings_data

    def to_innings_labels(self, innings):
        innings_array = [[state[v] for v in self.key_order if v != 'labels'] for state in innings]
        labels = innings[-1]['labels']
        return {
            'innings': innings_array,
            'labels': labels
        }


    def get_data_sequential(self, features=None):
        first_innings_data, second_innings_data = self.process_data(features)
        first_innings_data = [
            self.to_innings_labels(match) for match in first_innings_data
        ]
        second_innings_data = [
            self.to_innings_labels(match) for match in second_innings_data
        ]
        return first_innings_data, second_innings_data
