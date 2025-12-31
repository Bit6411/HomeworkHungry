import requests
import json

role_id_to_name = {
    "1": "website_administrator",
    "2": "school_administrator",
    "3": "state_school_teacher",
    "4": "state_school_student",
    "5": "tutor",
    "6": "home_schooled_student"
}

test_scenarios = [
    {
        "scenario": "Unauthenticated users",
        "tests": [
            {
                "test_case": "Supplying non-integer user ID and no active JSON body",
                "user_id": "notanint",
                "active": None,
                "current_role": None,
                "expected_status_code": 422
            },
            {
                "test_case": "Supplying a non-existent integer user ID and no active JSON body",
                # This user_id does not exist in the database
                "user_id": 10000,
                "active": None,
                "current_role": None,
                "expected_status_code": 422
            },
            {
                "test_case": "Supplying a non-existent integer user ID and a non-boolean active JSON body",
                # This user_id does not exist in the database
                "user_id": 10000,
                # active either takes True or False
                "active": "malformed",
                "current_role": None,
                "expected_status_code": 422
            },
            {
                "test_case": "Supplying a non-existent integer user ID and a valid boolean active JSON body",
                # This user_id does not exist in the database
                "user_id": 10000,
                # active takes either True or False
                "active": False,
                "current_role": None,
                "expected_status_code": 401
            },
            {
                "test_case": "Supplying a valid integer user ID corresponding to state school student and a non-boolean active JSON body",
                # This user_id does not exist in the database
                "user_id": 4,
                "active": "malformed",
                "current_role": None,
                "expected_status_code": 422
            },
            {
                "test_case": "Supplying a valid integer user ID corresponding to website administrator and a valid active JSON body",
                # This user_id does not exist in the database
                "user_id": 1,
                # Initially true, should remain True
                "active": False,
                "current_role": None,
                "expected_status_code": 401
            },
            {
                "test_case": "Supplying a valid integer user ID corresponding to state school student and a valid boolean active JSON body",
                # This user_id does not exist in the database
                "user_id": 4,
                # Initially set to True, and should remain True
                "active": False,
                "current_role": None,
                "expected_status_code": 401
            }                    
        ]
    },
    {
        "scenario": "Users that are not website administrators (trying ACTIVE school administrators)",
        "tests": [
            {
                "test_case": "Supplying non-integer user ID and no active JSON body",
                "user_id": "notanint",
                "active": None,
                "current_role": role_id_to_name.get("2"),
                "expected_status_code": 422
            },
            {
                "test_case": "Supplying a non-existent integer user ID and no active JSON body",
                # This user_id does not exist in the database
                "user_id": 10000,
                "active": None,
                "current_role": role_id_to_name.get("2"),
                "expected_status_code": 422
            },
            {
                "test_case": "Supplying a non-existent integer user ID and a non-boolean active JSON body",
                # This user_id does not exist in the database
                "user_id": 10000,
                # active either takes True or False
                "active": "malformed",
                "current_role": role_id_to_name.get("2"),
                "expected_status_code": 422
            },
            {
                "test_case": "Supplying a non-existent integer user ID and a valid boolean active JSON body",
                # This user_id does not exist in the database
                "user_id": 10000,
                # active takes either True or False
                "active": False,
                "current_role": role_id_to_name.get("2"),
                "expected_status_code": 403
            },
            {
                "test_case": "Supplying a valid integer user ID corresponding to state school student and a non-boolean active JSON body",
                "user_id": 4,
                "active": "malformed",
                "current_role": role_id_to_name.get("2"),
                "expected_status_code": 422
            },
            {
                "test_case": "Supplying a valid integer user ID corresponding to website administrator and a valid active JSON body",
                "user_id": 1,
                # Initially true, should remain True
                "active": False,
                "current_role": role_id_to_name.get("2"),
                # Regardless of role, active status of website administrator cannot be changed
                "expected_status_code": 403
            },
            {
                "test_case": "Supplying a valid integer user ID corresponding to state school administrator and a valid boolean active JSON body",
                "user_id": 10,
                # Remains True after first test scenario, and will remain True
                "active": False,
                "current_role": role_id_to_name.get("2"),
                # Only website administrators can change the active state of a user, hence 403
                "expected_status_code": 403
            }                    
        ]
    },
    {
        "scenario": "Users that are website administrators",
        "tests": [
            {
                "test_case": "Supplying non-integer user ID and no active JSON body",
                "user_id": "notanint",
                "active": None,
                "current_role": role_id_to_name.get("1"),
                "expected_status_code": 422
            },
            {
                "test_case": "Supplying a non-existent integer user ID and no active JSON body",
                # This user_id does not exist in the database
                "user_id": 10000,
                "active": None,
                "current_role": role_id_to_name.get("1"),
                "expected_status_code": 422
            },
            {
                "test_case": "Supplying a non-existent integer user ID and a non-boolean active JSON body",
                # This user_id does not exist in the database
                "user_id": 10000,
                # active either takes True or False
                "active": "malformed",
                "current_role": role_id_to_name.get("1"),
                "expected_status_code": 422
            },
            {
                "test_case": "Supplying a non-existent integer user ID and a valid boolean active JSON body",
                # This user_id does not exist in the database
                "user_id": 10000,
                # active takes either True or False
                "active": False,
                "current_role": role_id_to_name.get("1"),
                "expected_status_code": 404
            },
            {
                "test_case": "Supplying a valid integer user ID corresponding to state school student and a non-boolean active JSON body",
                "user_id": 4,
                "active": "malformed",
                "current_role": role_id_to_name.get("1"),
                "expected_status_code": 422
            },
            {
                "test_case": "Supplying a valid integer user ID corresponding to website administrator and a valid active JSON body",
                "user_id": 1,
                # Initially true, should remain True
                "active": False,
                "current_role": role_id_to_name.get("2"),
                # Regardless of role, active status of website administrator cannot be changed
                "expected_status_code": 403
            },
            {
                "test_case": "Supplying a valid integer user ID corresponding to state school administrator and a valid boolean active JSON body",
                "user_id": 10,
                # Remains True after previous tests, and should become False
                "active": False,
                "current_role": role_id_to_name.get("1"),
                # Only website administrators can change the active state of a user, hence 200
                "expected_status_code": 200
            }                    
        ]
    }
]

for test_scenario in test_scenarios:
    print(f'Starting tests for \"{test_scenario["scenario"]}\"')
    
    for test in test_scenario["tests"]:
        # print(f'Starting test for "{test["test_case"]}"')
        if test_scenario["scenario"] == "Unauthenticated users":
            if test["active"] is None:
                r = requests.patch(f'http://localhost:8000/users/{test["user_id"]}/update-active')
            else:
                r = requests.patch(f'http://localhost:8000/users/{test["user_id"]}/update-active', json={
                    "active": test["active"]
                })

        elif test_scenario["scenario"] in [
            "Users that are not website administrators (trying ACTIVE school administrators)",
            "Users that are website administrators"
        ]:
            with requests.Session() as s:
                if test_scenario["scenario"] == "Users that are not website administrators (trying ACTIVE school administrators)": 
                    # Login as ACTIVE school administrator
                    r = s.post("http://localhost:8000/login", data={
                        "email": "lena.whitmore@school1.org",
                        "password": "lenapassword"
                    })
                elif test_scenario["scenario"] == "Users that are website administrators":
                    # Login as website administrator
                    r = s.post("http://localhost:8000/login", data={
                        "email": "admin@homeworkhungry.co.uk",
                        "password": "adminpassword123"
                    }) 
                else:
                    input("STOP! YOU MADE A MISTAKE IN YOUR CODE")   

                if test["active"] is None:
                    r = s.patch(f'http://localhost:8000/users/{test["user_id"]}/update-active')
                else:
                    r = s.patch(f'http://localhost:8000/users/{test["user_id"]}/update-active', json={
                        "active": test["active"]
                    })
        else:
            input("STOP! YOU MADE A MISTAKE IN YOUR CODE")
        
        if r.status_code == test["expected_status_code"]:
            test_outcome = "PASS"
        else:
            test_outcome = "FAIL"

        print(f'"{test["test_case"]}": {test_outcome}')
        test["actual_status_code"] = r.status_code
        test["response"] = r.json()
        test["test_outcome"] = test_outcome

with open("update_active_results.json", "w") as f:
    json.dump(test_scenarios, f, indent=4)