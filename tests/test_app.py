ACTIVITY = "Chess Club"
EMAIL = "new.student@mergington.edu"


def participants(client, activity=ACTIVITY):
    return client.get("/activities").json()[activity]["participants"]


def signup(client, activity=ACTIVITY, email=EMAIL):
    return client.post(f"/activities/{activity}/signup", params={"email": email})


def unregister(client, activity=ACTIVITY, email=EMAIL):
    return client.delete(f"/activities/{activity}/signup", params={"email": email})


def test_root_redirects_to_static_index(client):
    # Arrange
    expected_location = "/static/index.html"

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code in (302, 307)
    assert response.headers["location"] == expected_location


def test_get_activities_returns_expected_shape(client):
    # Arrange
    expected_keys = {"description", "schedule", "max_participants", "participants"}

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert ACTIVITY in data
    for details in data.values():
        assert expected_keys <= details.keys()


def test_signup_success(client):
    # Arrange
    assert EMAIL not in participants(client)

    # Act
    response = signup(client)

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {EMAIL} for {ACTIVITY}"}
    assert EMAIL in participants(client)


def test_signup_unknown_activity(client):
    # Arrange
    unknown_activity = "Nope"

    # Act
    response = signup(client, activity=unknown_activity)

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_duplicate_rejected(client):
    # Arrange
    signup(client)

    # Act
    response = signup(client)

    # Assert
    assert response.status_code == 400
    assert participants(client).count(EMAIL) == 1


def test_unregister_success(client):
    # Arrange
    existing = participants(client)[0]

    # Act
    response = unregister(client, email=existing)

    # Assert
    assert response.status_code == 200
    assert existing not in participants(client)


def test_unregister_unknown_activity(client):
    # Arrange
    unknown_activity = "Nope"

    # Act
    response = unregister(client, activity=unknown_activity)

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_not_signed_up(client):
    # Arrange
    assert EMAIL not in participants(client)

    # Act
    response = unregister(client)

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_signup_then_unregister_round_trip(client):
    # Arrange
    original = participants(client)

    # Act
    signup(client)
    unregister(client)

    # Assert
    assert participants(client) == original
