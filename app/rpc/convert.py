"""Mengubah data Python (dict, list, angka, teks) menjadi pesan Protobuf dan sebaliknya.

Aturannya dijelaskan di kepala belajar.proto. Pasangannya di FE: toPlain dan fromPlain di FE/src/rpc.js.
Kunci yang tidak ada di skema ditolak, supaya data yang lupa didaftarkan tidak hilang diam-diam.
"""

from datetime import date, datetime
from typing import Any

from google.protobuf.descriptor import Descriptor, FieldDescriptor
from google.protobuf.message import Message


def _is_list_wrapper(desc: Descriptor) -> bool:
    return desc.name.endswith(("List", "Map")) and [f.name for f in desc.fields] == ["values"]


def _is_choice(desc: Descriptor) -> bool:
    return desc.name.endswith("Value") and len(desc.oneofs) == 1 and len(desc.oneofs[0].fields) == len(desc.fields)


def _is_map(field: FieldDescriptor) -> bool:
    return field.message_type is not None and field.message_type.GetOptions().map_entry


def _scalar(field: FieldDescriptor, value: Any) -> Any:
    if field.type == FieldDescriptor.TYPE_STRING and isinstance(value, (datetime, date)):
        return value.isoformat()
    return value


# ---------- Python -> Protobuf ----------


def to_message(cls: type[Message], value: Any) -> Message:
    msg = cls()
    _fill(msg, value)
    return msg


def _fill(msg: Message, value: Any) -> None:
    """Isi pesan dari nilai Python. Pembungkus (...List, ...Map, ...Value) menerima nilainya langsung."""
    desc = msg.DESCRIPTOR
    msg.SetInParent()
    if _is_list_wrapper(desc):
        _set(msg, desc.fields_by_name["values"], value)
    elif _is_choice(desc):
        if value is None:
            return
        for field in desc.fields:
            if field.message_type is not None:
                matches = isinstance(value, dict)
            elif field.type == FieldDescriptor.TYPE_STRING:
                matches = isinstance(value, str)
            else:
                matches = isinstance(value, int) and not isinstance(value, bool)
            if matches:
                _set(msg, field, value)
                return
        raise TypeError(f"{desc.full_name} tidak bisa memuat {value!r}")
    else:
        if not isinstance(value, dict):
            raise TypeError(f"{desc.full_name} butuh objek, bukan {type(value).__name__}")
        unknown = set(value) - set(desc.fields_by_name)
        if unknown:
            raise KeyError(f"{desc.full_name} tidak punya field {sorted(unknown)}")
        for name, item in value.items():
            if item is not None:
                _set(msg, desc.fields_by_name[name], item)


def _set(msg: Message, field: FieldDescriptor, value: Any) -> None:
    target = getattr(msg, field.name)
    if _is_map(field):
        value_field = field.message_type.fields_by_name["value"]
        numeric_keys = field.message_type.fields_by_name["key"].type != FieldDescriptor.TYPE_STRING
        for key, item in value.items():
            key = int(key) if numeric_keys else key  # kunci JSON selalu teks
            if value_field.message_type is not None:
                _fill(target[key], item)
            else:
                target[key] = _scalar(value_field, item)
    elif field.is_repeated:
        for item in value:
            if field.message_type is not None:
                _fill(target.add(), item)  # None di dalam daftar hanya boleh untuk ...Value
            else:
                target.append(_scalar(field, item))
    elif field.message_type is not None:
        _fill(target, value)
    else:
        setattr(msg, field.name, _scalar(field, value))


# ---------- Protobuf -> Python ----------


def from_message(msg: Message) -> Any:
    """Kebalikan dari to_message. Field yang tidak diisi menjadi None."""
    desc = msg.DESCRIPTOR
    if _is_list_wrapper(desc):
        return _get(msg, desc.fields_by_name["values"])
    if _is_choice(desc):
        name = msg.WhichOneof(desc.oneofs[0].name)
        return None if name is None else _get(msg, desc.fields_by_name[name])
    return {field.name: _get(msg, field) for field in desc.fields}


def _get(msg: Message, field: FieldDescriptor) -> Any:
    value = getattr(msg, field.name)
    if _is_map(field):
        value_field = field.message_type.fields_by_name["value"]
        if value_field.message_type is not None:
            return {k: from_message(v) for k, v in value.items()}
        return dict(value)
    if field.is_repeated:
        return [from_message(v) for v in value] if field.message_type is not None else list(value)
    if field.has_presence and not msg.HasField(field.name):
        return None
    return from_message(value) if field.message_type is not None else value
