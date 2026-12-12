import pytest

from columnar import (delta_decode, delta_encode, dict_decode, dict_encode,
                      rle_decode, rle_encode, varint_decode, varint_encode)


def test_dictionary_round_trip_and_size():
    values = ["red", "green", "red", "blue", "red", "green"]
    codes, dictionary = dict_encode(values)
    assert dict_decode(codes, dictionary) == values
    assert dictionary == ["red", "green", "blue"]
    assert max(codes) < len(dictionary)


def test_dictionary_handles_empty_and_single():
    assert dict_encode([]) == ([], [])
    assert dict_decode(*dict_encode(["x"])) == ["x"]


def test_dictionary_rejects_bad_input():
    with pytest.raises(TypeError):
        dict_encode([1, 2])
    with pytest.raises(ValueError):
        dict_decode([0, 5], ["a"])


def test_rle_round_trip():
    values = [1, 1, 1, 2, 2, 3, 1, 1]
    runs = rle_encode(values)
    assert runs == [(1, 3), (2, 2), (3, 1), (1, 2)]
    assert rle_decode(runs) == values
    assert rle_decode(rle_encode([])) == []


def test_rle_rejects_bad_runs():
    with pytest.raises(ValueError):
        rle_decode([(1, 0)])


def test_delta_round_trip_on_sorted_and_unsorted_values():
    for values in ([100, 101, 105, 200], [5, 3, 9, 1], [7], []):
        assert delta_decode(delta_encode(values)) == values
    assert delta_encode([10, 12, 15]) == [10, 2, 3]
    with pytest.raises(TypeError):
        delta_encode([1.5])


def test_varint_round_trip_and_small_numbers_use_one_byte():
    values = [0, 1, 127, 128, 300, 16383, 16384, 2 ** 31, 2 ** 40]
    encoded = varint_encode(values)
    assert varint_decode(encoded) == values
    assert len(varint_encode([1, 2, 3])) == 3
    assert len(varint_encode([128])) == 2


def test_varint_rejects_bad_input():
    with pytest.raises(ValueError):
        varint_encode([-1])
    with pytest.raises(TypeError):
        varint_encode(["x"])
    with pytest.raises(ValueError):
        varint_decode(b"\x80")           # continuation bit with nothing after it
