from models import Prefecture


# 都道府県一覧にアクセスすると登録済みの都道府県名・県庁所在地・緯度・経度が表示される
def test_prefecture_list_displays_prefectures(client, test_db) -> None:
    aichi = Prefecture.get(Prefecture.name == "愛知県")
    response = client.get("/prefectures/")

    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "愛知県" in body
    assert "名古屋市" in body
    assert str(aichi.lat) in body
    assert str(aichi.lon) in body


# 都道府県が0件の場合は「まだ登録がありません」と表示される
def test_prefecture_list_empty_message(client, test_db) -> None:
    with test_db.bind_ctx([Prefecture]):
        Prefecture.delete().execute()
        response = client.get("/prefectures/")

    assert response.status_code == 200
    assert "まだ登録がありません" in response.get_data(as_text=True)