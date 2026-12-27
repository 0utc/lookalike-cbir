from eval.run_eval import find_twins


def test_products_with_the_same_image_are_twins():
    twins = find_twins({1: "a.jpg", 2: "a.jpg", 3: "b.jpg"})
    assert twins[1] == twins[2] == {1, 2}
    assert twins[3] == {3}