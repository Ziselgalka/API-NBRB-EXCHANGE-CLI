import json
import sys
from datetime import datetime, timedelta

import requests


## Error interface
def print_error_box(title, line1, line2):
    width = 58
    print(f"\n╭─ {title} {'─' * (width - len(title) - 4)}╮")
    print(f"│  ✖ {line1:<{width - 5}}│")
    if line2:
        print(f"│    {line2:<{width - 5}}│")
    print(f"╰{'─' * (width - 1)}╯\n")


## Analasys of data of the whole API request
def rate_change(min_value, max_value, min_value_Date, max_value_Date, sum_values, count_num, start_rate, end_rate, currency, start_Date, end_Date):
    spread = round(max_value - min_value, 11)
    spread = number_proccess(spread)

    change = round(end_rate - start_rate, 11)
    change = number_proccess(change)
    if float(change) > 0:
        change = f"+{change}"
    change_percent = round((end_rate - start_rate) / start_rate * 100, 11)
    if float(change_percent) > 0:
        change_percent = f"+{change_percent:.2f}"
        change_symbol = "▲"
    elif float(change_percent) < 0:
        change_percent = f"{change_percent:.2f}"
        change_symbol = "▼"
    else:
        change_percent = f"{change_percent:.2f}"
        change_symbol = "•"

    average = round(sum_values / count_num, 11)
    average = number_proccess(average)

    start_rate = number_proccess(start_rate)
    end_rate = number_proccess(end_rate)
    min_value = number_proccess(min_value)
    max_value = number_proccess(max_value)

    title = f" SUMMARY: {currency} ({start_Date.strftime('%Y-%m-%d')} — {end_Date.strftime('%Y-%m-%d')}) "
    line1 = f"Start rate : {start_rate} BYN  |  Min : {min_value} ({min_value_Date})"
    line2 = f"End rate   : {end_rate} BYN  |  Max : {max_value} ({max_value_Date})"
    line3 = f"Change     : {change} BYN ({change_percent}%) {change_symbol}"
    line4 = f"Average    : {average} BYN  |  Spread : {spread} BYN"


    width = 70
    print(f"\n╭─ {title} {'─' * (width - len(title) - 3)}╮")
    print(f"│  {line1:<{width - 2}}│")
    print(f"│  {line2:<{width - 2}}│")
    print(f"│  {line3:<{width - 2}}│")
    print(f"│  {line4:<{width - 2}}│")
    print(f"╰{'─' * width}╯\n")


def number_proccess(num):
    if abs(num) < 0.01 :
        return f"{num:.11f}".rstrip("0").rstrip(".")
    else:
        return f"{num:.4f}"


## Analasys of the commind data and showing as a table
def rate_info(current_num, date_str, rate_str = None):
    w1, w2, w3 = 14, 14, 28

    print_current_rate_str = number_proccess(current_num)

    if rate_str == None:
        print(f"\n┌{'─' * w1}┬{'─' * w2}┬{'─' * w3}┐")
        print(f"│ {'Date':<{w1 - 2}} │ {'Rate (BYN)':<{w2 - 2}} │ {'Daily change':<{w3 - 2}} │")
        print(f"├{'─' * w1}┼{'─' * w2}┼{'─' * w3}┤")

        change_str = "-"
        print(f"│ {date_str:<{w1 - 2}} │ {print_current_rate_str:<{w2 - 2}} │ {change_str:<{w3 - 2}} │")
    else:
        change_str = round(current_num - rate_str, 11)
        change_str = number_proccess(change_str)
        if float(change_str) > 0:
            change_str = f"+{change_str}"
        else:
            change_str = f"{change_str}"

        change_percent = round((current_num - rate_str) / rate_str * 100, 11)
        if float(change_percent) > 0:
            change_percent = f"+{change_percent:.2f}"
            change_symbol = "▲"
        elif float(change_percent) < 0:
            change_percent = f"{change_percent:.2f}"
            change_symbol = "▼"
        else:
            change_percent = f"{change_percent:.2f}"
            change_symbol = "•"

        full_change =f"{change_str} ({change_percent}%) {change_symbol}"
        print(f"│ {date_str:<{w1 - 2}} │ {print_current_rate_str:<{w2 - 2}} │ {full_change:<{w3 - 2}} │")


## Showing the result line by line
def create_info_request(Cur_Code_list, start_Date, end_Date, currency):
    ## Create variables for setting start and end values
    cycle_counter = True

    for item in Cur_Code_list:
        current_start_Date = datetime.strptime(item["Cur_DateStart"][:10], "%Y-%m-%d")
        current_end_Date = datetime.strptime(item["Cur_DateEnd"][:10], "%Y-%m-%d")

        if start_Date > current_end_Date or end_Date < current_start_Date:
            continue

        request_start_Date = max(start_Date, current_start_Date)
        request_end_Date = min(end_Date, current_end_Date)
        while True:
            if request_end_Date - request_start_Date > timedelta(days = 365):
                request_end_Date_proccessed = request_start_Date + timedelta(days = 365)

                respond = request_exception(
                f"https://api.nbrb.by/exrates/rates/dynamics/{item['Cur_ID']}",
                {"Date", "Cur_OfficialRate"},
                {"startDate": request_start_Date.strftime("%Y-%m-%d"), "endDate": request_end_Date_proccessed.strftime("%Y-%m-%d")}
                            )

                request_start_Date = request_end_Date_proccessed + timedelta(days = 1) 

                leave_choice = False
            else:
                respond = request_exception(
                f"https://api.nbrb.by/exrates/rates/dynamics/{item['Cur_ID']}",
                {"Date", "Cur_OfficialRate"},
                {"startDate": request_start_Date.strftime("%Y-%m-%d"), "endDate": request_end_Date.strftime("%Y-%m-%d")}
                            )              
                leave_choice = True
                                
            if respond == False:
                return print_error_box(
                    "DATA STREAM INTERRUPTED",
                    "Connection lost while loading historical chunks.",
                    "Remaining rows and summary were cancelled."
                )
            else:
                for answer in respond:
                    if datetime.strptime(answer["Date"][:10], "%Y-%m-%d") < datetime(2000, 1, 1):
                        current_num = round(answer['Cur_OfficialRate'] / 10_000_000 , 11)
                    elif datetime.strptime(answer["Date"][:10], "%Y-%m-%d") < datetime(2016, 7, 1) and datetime.strptime(answer["Date"][:10], "%Y-%m-%d") >= datetime(2000, 1, 1):
                        current_num = round(answer['Cur_OfficialRate'] / 10_000, 11)
                    else:
                        current_num = answer['Cur_OfficialRate']

                    date_str = answer['Date'][:10]

                    if cycle_counter:
                        min_value = current_num
                        if min_value == current_num:
                            min_value_Date = answer['Date'][:10]
                        max_value = current_num
                        if max_value == current_num:
                            max_value_Date = answer['Date'][:10]
                        start_rate = current_num
                        count_num = 1
                        sum_values = current_num

                        rate_info(current_num, date_str)

                        rate_str = current_num
                        cycle_counter = False
                    else:
                        min_value = min(current_num, min_value)
                        if min_value == current_num:
                            min_value_Date = answer['Date'][:10]

                        max_value = max(current_num, max_value)
                        if max_value == current_num:
                            max_value_Date = answer['Date'][:10]

                        sum_values += current_num
                        count_num += 1

                        rate_info(current_num, date_str, rate_str)

                        rate_str = current_num  

            if leave_choice:
                break


    if not cycle_counter:
        w1, w2, w3 = 14, 14, 28
        print(f"└{'─' * w1}┴{'─' * w2}┴{'─' * w3}┘")
        rate_change(
            min_value, max_value, min_value_Date, max_value_Date,
            sum_values, count_num, start_rate, rate_str,
            currency, start_Date, end_Date
        )
    else:
        print("[!] No exchange rate data found for the selected period.\n")

## Input date interval, checking for the right interval bounds
def date_interval(Cur_Code_list, interval_name): 
    while True:
        str_Date = input(f"> {interval_name} date (YYYY-MM-DD): ").strip()
        try:
            Date = datetime.strptime(str_Date, "%Y-%m-%d")

            Cur_DateStart = datetime.strptime(Cur_Code_list[0]["Cur_DateStart"][:10], "%Y-%m-%d")
            Cur_DateEnd = datetime.strptime(Cur_Code_list[0]["Cur_DateEnd"][:10], "%Y-%m-%d")
            for item in Cur_Code_list:
                Cur_DateStart = min(datetime.strptime(item["Cur_DateStart"][:10], "%Y-%m-%d"), Cur_DateStart)
                Cur_DateEnd = max(datetime.strptime(item["Cur_DateEnd"][:10], "%Y-%m-%d"), Cur_DateEnd)

            bottom_date = datetime(1995, 3, 29).strftime("%Y-%m-%d") 
            Cur_DateStart = max(Cur_DateStart, datetime.strptime(bottom_date,"%Y-%m-%d"))
            if Date < Cur_DateStart:
                print(f"[!] Date out of range. Minimum allowed: {Cur_DateStart.strftime('%Y-%m-%d')}\n")
                continue

            today_date = datetime.now().strftime("%Y-%m-%d") 
            Cur_DateEnd = min(Cur_DateEnd, datetime.strptime(today_date,"%Y-%m-%d"))
            if Date > Cur_DateEnd:
                print(f"[!] Date out of range. Maximum allowed: {Cur_DateEnd.strftime('%Y-%m-%d')}\n")
                continue
        except ValueError:
            print("[!] Invalid format. Expected YYYY-MM-DD.\n")
            continue
        else:
            return Date


## Input currency data and forming a request info
def input_data():
    data = request_exception("https://api.nbrb.by/exrates/currencies", set())
    if data == False:
        return

    Cur_Code_list = []

    ## Currency input check
    while True:
        currency = input("> Enter currency code (e.g., USD, EUR, RUB): ").strip().upper()
        for item in data:
            if item["Cur_Abbreviation"] == currency:
                if item["Cur_Periodicity"] == 0:
                    periodicity = "by day"
                else:
                    periodicity = "by month"

                Cur_Code_list.append({"Cur_ID": item["Cur_ID"],"Cur_DateStart": item["Cur_DateStart"], "Cur_DateEnd": item["Cur_DateEnd"], "Cur_Periodicity": periodicity})

                ## Searching for the date interval
                current_start_Date_sorting = datetime.strptime(item["Cur_DateStart"][:10], "%Y-%m-%d")
                current_end_Date_sorting = datetime.strptime(item["Cur_DateEnd"][:10], "%Y-%m-%d")

                if len(Cur_Code_list) == 1:
                    local_start_Date = current_start_Date_sorting
                    local_end_Date = current_end_Date_sorting

                local_start_Date = min(local_start_Date, current_start_Date_sorting)
                local_end_Date = max(local_end_Date, current_end_Date_sorting)
        
                print(
                f"ID: {item['Cur_ID']} | "
                f"Periodicity {periodicity} | "
                f"{item['Cur_DateStart'][:10]} — {item['Cur_DateEnd'][:10]}")
                
        if len(Cur_Code_list) == 0:
            print(f"[!] Error. {currency} is not in the list. Try again\n")
            continue
        else:
            Cur_Code_list.sort(key = lambda x : x["Cur_DateStart"])

            bottom_date = datetime(1995, 3, 29).strftime("%Y-%m-%d") 
            local_start_Date = max(local_start_Date, datetime.strptime(bottom_date,"%Y-%m-%d"))

            today_date = datetime.now().strftime("%Y-%m-%d") 
            local_end_Date = min(local_end_Date, datetime.strptime(today_date,"%Y-%m-%d"))
            print(f"\n✔ Currency {currency} found (available range: {local_start_Date.strftime('%Y-%m-%d')} — {local_end_Date.strftime('%Y-%m-%d')})\n")
            break

    ## Date interval input check
    while True:
        ## Start of date interval
        start_Date = date_interval(Cur_Code_list, "Start")

        ## End of data interval
        end_Date = date_interval(Cur_Code_list, "End")

        if end_Date < start_Date:
            print(f"[!] Invalid range. End date cannot be earlier than start date ({start_Date.strftime('%Y-%m-%d')})\n")
            continue
        else:
            break

    create_info_request(Cur_Code_list, start_Date, end_Date, currency)


## Creating a API request and controling exceptions and foramt of the response
def request_exception(path, user_keys, parameters = None):
    try:
        response = requests.get(
            path,
            params=parameters,
            timeout=5
        )
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        code = e.response.status_code if e.response is not None else "UNKNOWN"
        print_error_box(
            f"SERVER ERROR ({code})",
            "The NBRB server returned an error response.",
            "Please try again later."
        )
        return False
    except requests.exceptions.Timeout:
        print_error_box(
            "REQUEST TIMEOUT",
            "The server took too long to respond.",
            "Check your connection or try again later."
        )
        return False
    except requests.exceptions.ConnectionError:
        print_error_box(
            "CONNECTION ERROR",
            "No internet connection.",
            "Check your network settings and try again."
        )
        return False
    except requests.exceptions.RequestException:
        print_error_box(
            "REQUEST FAILED",
            "An unexpected error occurred during the request.",
            "Please try again later."
        )
        return False
    else:
        try:
            data = response.json()

            ## Verification of the right format of the page
            if not isinstance(data, list):
                raise TypeError

            for item in data:
                if not isinstance(item, dict):
                    raise TypeError
                if not user_keys <= item.keys():
                    raise KeyError
        except TypeError:
            print_error_box(
                "CORRUPTED RESPONSE",
                "The received data structure is invalid.",
                "Expected a list of currency records."
            )
            return False
        except KeyError:
            print_error_box(
                "INVALID SCHEMA",
                "Missing required data fields in the API response.",
                "The endpoint may not support these parameters."
            )
            return False
        except json.JSONDecodeError:
            print_error_box(
                "JSON PARSE ERROR",
                "Failed to decode the server response as JSON.",
                "The page might be an HTML error or plain text."
            )
            return False
        else:
            return data


## Working with main menu and main menu interface
def main():
    sys.stdout.reconfigure(encoding="utf-8")


    title = "NBRB EXCHANGE CLI"
    subtitle = "National Bank of the Republic of Belarus API Client"
    
    width = 58
    print(f"╭{'─' * width}╮")
    print(f"│  {title:<{width - 4}}  │")
    print(f"│  {subtitle:<{width - 4}}  │")
    print(f"╰{'─' * width}╯")

    while True:
        width = 27
        print(f"\n┌─ Main menu {'─' * (width - 12)}┐")
        print(f"│ {'[1] Create an API request':<{width - 2}} │")
        print(f"│ {'[0] Exit':<{width - 2}} │")
        print(f"└{'─' * width}┘\n")

        while True:
            user_choice = input("> Your choice: ").strip()

            match user_choice:
                case "0":
                    print("\n👋 Session closed. Goodbye!")
                    sys.exit()
                case "1":
                    print()
                    input_data()
                    break
                case _:
                    print("✖ Invalid input. Please enter 1 or 0.\n")
                    continue

if __name__ == "__main__":
    main()