import requests
import os
import json
from dotenv import load_dotenv

load_dotenv()
username = os.getenv('FRCUSER')
api_key = os.getenv('KEY')



great_northern = 'NDGF'
granite_city = 'MNMI2'
galileo = 'GALILEO'
tournament_levels = ['None','Practice','Qualification', 'Playoffs']

event_code = great_northern
team_number = ''
week_number = ''
tournament_level = tournament_levels[2]
match_number = ''

frc_url = 'https://frc-api.firstinspires.org/v3.0/{year}/'
event_list = 'events?eventCode={event_code}&teamNumber={team_number}&districtCode=&excludeDistrict=&weekNumber={week_number}&tournamentType='
event_schedule = 'schedule/{event_code}?tournamentLevel={tournament_level}&teamNumber={team_number}start=&end='
detailed_results =  'scores/{event_code}/{tournament_level}?matchNumber={match_number}&start=&end='
match_results = 'matches/{event_code}?tournamentLevel=qual&teamNumber={team_number}&matchNumber={match_number}&start=&end='
# team_list = f'teams?teamNumber=&eventCode=&districtCode=&state=&page='
team_list_endpoint = 'teams?teamNumber=&eventCode={event_code}&districtCode=&state=&page='
# event_list = 'events?eventCode=&teamNumber=&districtCode=&excludeDistrict=&weekNumber&tournamentType'
teamdict = {}

def get_team_events(year = '2026', team_number='2883'):

    api_url = frc_url.format(year=year)+ event_list.format(team_number=team_number, event_code='', week_number='')
    print(api_url)

    response = getresponse(api_url)
    # print(json.dumps(getresponse(response),indent=2))
    for event in response["Events"]:
        print(event['name'] + "(" + event['code'] + ") " + event['dateStart'])

    

def getresponse(event_url):

    page = 1
    lastpage = False
    teamlist = []

    while not lastpage:
        r = requests.get(event_url + str(page), auth = (username,api_key))
        if r.status_code == 200:

            teamdetail = r.json()
            # print(teamdetail)
            try:
                teamlist = teamlist + teamdetail['teams']
                if teamdetail['pageCurrent']==teamdetail['pageTotal']:
                    lastpage = True
                else:
                    page+=1
            except:
                lastpage = True
                print("no team or page")
                

        else:
            print(f'Error in request {r.status_code}: {r.reason} - {r.text}')
    return teamdetail



def create_teamlist(year = '2026', event = event_code, team_number=''):
    event_url = frc_url.format(year=year) + team_list_endpoint.format(event_code=event)
    #print(url)

    page = 1
    lastpage = False
    teamlist = []


    while not lastpage:
        r = requests.get(event_url + str(page), auth = (username,api_key))
        if r.status_code == 200:
            teamdetail = r.json()
            teamlist = teamlist + teamdetail['teams']
            if teamdetail['pageCurrent']==teamdetail['pageTotal']:
                lastpage = True
            else:
                page+=1

        else:
            print(f'Error in request {r.status_code}: {r.reason} - {r.text}')

    # with open("teamlist.json", 'w') as f:
    #     json.dump(teamlist,f, indent=4)


    for team in teamlist:
        teamdict[team['teamNumber']] = team['nameShort']
        # print(team['nameShort'])
    
    return teamdict


#print(username)
#print(api_key)

def build_schedule(year = '2026', event = event_code, team = ''):
    schedule_url = frc_url.format(year=year) + event_schedule.format(event_code=event,tournament_level=tournament_level,team_number=team)
 
    r = requests.get(schedule_url, auth = (username,api_key))
    if r.status_code == 200:
        schedule = r.json()
    else:
        print(f'Error in request {r.status_code}: {r.reason} - {r.text}')
    jsonexport = {}


    matches = []
    for match in schedule['Schedule']:
        bluestation = []
        redstation = []
        refactor_match = {}
        teamarr = {}

        for team in match['teams']:
            team['name'] = teamdict.get(team['teamNumber'], 'Unknown')

            if 'Blue' in team['station']:         
                bluestation.append(team.copy())
            else:
                redstation.append(team.copy())

        teamarr['red'] = redstation
        teamarr['blue'] = bluestation
        refactor_match['matchNumber'] = match['matchNumber']

        refactor_match['teams'] = teamarr


        matches.append(refactor_match)


    jsonexport['matches']= matches


    filename = 'qual matches.json'
    with open(filename, 'w')as f:
        json.dump(jsonexport, f, indent=4) 

    return matches

def main():
    create_teamlist()
    build_schedule()


if __name__ == '__main__':
    main()