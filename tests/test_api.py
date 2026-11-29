import pytest

URL = "/api/v1/search/image"


def post_image(client, data, name="q.jpg", ctype="image/jpeg", **form):
    return client.post(URL, files={"image": (name, data, ctype)}, data=form)


def code(r):
    return r.json()["error"]["code"]


# ---- catalog endpoints
def test_health_and_categories(client):
    assert client.get("/api/v1/health").json() == {"status": "ok", "catalog_size": 20}
    assert [c["slug"] for c in client.get("/api/v1/categories").json()] == ["chair", "shoes"]


def test_suggestions_multi_category_and_seed(client):
    a = client.get("/api/v1/products/suggestions", params={"limit": 6, "seed": 1}).json()
    b = client.get("/api/v1/products/suggestions", params={"limit": 6, "seed": 1}).json()
    assert len(a) == 6 and a == b
    assert len({p["category"]["slug"] for p in a}) == 2


def test_products_pagination_and_filters(client):
    r = client.get("/api/v1/products", params={"page": 2, "page_size": 5}).json()
    assert len(r["items"]) == 5 and r["total"] == 20 and r["page"] == 2
    get = lambda **p: client.get("/api/v1/products", params=p).json()["total"]
    assert get(in_stock="true") == 16
    assert get(min_price=25) == 6
    assert get(max_price=15) == 5
    assert get(brand="acme") == 10
    assert get(category="shoes") == 10


def test_product_detail_and_404(client):
    p = client.get("/api/v1/products/3").json()
    assert p["id"] == 3 and p["image_url"] == "/images/03/img3.jpg" and p["in_stock"] is True
    r = client.get("/api/v1/products/9999")
    assert r.status_code == 404 and code(r) == "not_found"


# ---- text search
def test_text_search(client):
    r = client.get("/api/v1/search/text", params={"q": "red"}).json()
    assert r["total"] == 10 and r["results"][0]["score"] is None and not r["no_relevant_result"]


def test_text_search_no_match(client):
    r = client.get("/api/v1/search/text", params={"q": "red", "category": "chair"}).json()
    assert r["results"] == [] and r["no_relevant_result"] is True


@pytest.mark.parametrize("params", [{}, {"q": "   "}, {"q": ""}])
def test_text_search_invalid_query(client, params):
    r = client.get("/api/v1/search/text", params=params)
    assert r.status_code == 422 and code(r) == "validation_error"


# ---- image search: success
def test_image_search_sorted_and_limited(client, img):
    r = post_image(client, img(), top_k="5")
    body = r.json()
    scores = [x["score"] for x in body["results"]]
    assert r.status_code == 200 and len(scores) == 5 and scores == sorted(scores, reverse=True)
    assert [x["rank"] for x in body["results"]] == [1, 2, 3, 4, 5]
    assert body["model"] == "mobilenet_v2" and body["no_relevant_result"] is False


@pytest.mark.parametrize("fmt", ["PNG", "WEBP"])
def test_png_and_webp_accepted(client, img, fmt):
    assert post_image(client, img(fmt)).status_code == 200


def test_image_search_with_filters(client, img):
    r = post_image(client, img(), category="shoes", in_stock="true").json()
    assert r["results"] and all(x["product"]["category"]["slug"] == "shoes" and x["product"]["in_stock"]
                                for x in r["results"])
    r = post_image(client, img(), q="wooden").json()
    assert r["results"] and all("Wooden" in x["product"]["name"] for x in r["results"])


def test_filters_match_nothing(client, img):
    r = post_image(client, img(), q="zzzz")
    assert r.status_code == 200 and r.json()["results"] == [] and r.json()["no_relevant_result"] is True


def test_no_relevant_result(strict_client, img):
    r = post_image(strict_client, img())
    assert r.status_code == 200 and r.json()["no_relevant_result"] is True and r.json()["results"] == []


# ---- image search: error cases (M10)
def test_wrong_type_is_415(client):
    r = post_image(client, b"hello world", "a.txt", "text/plain")
    assert r.status_code == 415 and code(r) == "invalid_file_type"


def test_type_decided_by_content_not_name(client):
    r = post_image(client, b"just text", "fake.jpg", "image/jpeg")
    assert r.status_code == 415


def test_too_large_is_413(client):
    r = post_image(client, b"\xff\xd8\xff" + b"0" * (5 * 1024 * 1024))
    assert r.status_code == 413 and code(r) == "file_too_large"


def test_corrupt_image_is_422(client):
    r = post_image(client, b"\xff\xd8\xff" + b"garbage" * 20)
    assert r.status_code == 422 and code(r) == "invalid_image"


def test_empty_file_is_422(client):
    r = post_image(client, b"")
    assert r.status_code == 422 and code(r) == "invalid_image"


def test_missing_image_is_422(client):
    r = client.post(URL, data={"q": "chair"})
    assert r.status_code == 422 and code(r) == "validation_error"


@pytest.mark.parametrize("form", [{"top_k": "0"}, {"top_k": "51"}, {"model": "foo"}])
def test_bad_parameters_are_422(client, img, form):
    r = post_image(client, img(), **form)
    assert r.status_code == 422 and code(r) == "validation_error"


def test_empty_catalog_is_503(empty_client, img):
    assert code(post_image(empty_client, img())) == "catalog_empty"
    assert post_image(empty_client, img()).status_code == 503
    assert empty_client.get("/api/v1/search/text", params={"q": "a"}).status_code == 503
    assert empty_client.get("/api/v1/products/suggestions").status_code == 503