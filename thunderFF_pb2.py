# -*- coding: utf-8 -*-
# ╔══════════════════════════════════════════════════════════════════════╗
# ║                                                                      ║
# ║   ██████╗  █████╗ ███████╗██╗███╗   ██╗                              ║
# ║   ██╔══██╗██╔══██╗██╔════╝██║████╗  ██║                              ║
# ║   ██████╔╝███████║█████╗  ██║██╔██╗ ██║                              ║
# ║   ██╔══██╗██╔══██║██╔══╝  ██║██║╚██╗██║                              ║
# ║   ██║  ██║██║  ██║██║     ██║██║ ╚████║                              ║
# ║   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═══╝                              ║
# ║                                                                      ║
# ║                  ★   R A F I N   T x T   ★                           ║
# ║                  P R E M I U M   E D I T I O N                       ║
# ║                                                                      ║
# ╚══════════════════════════════════════════════════════════════════════╝
#
#  ┌──────────────────────────────────────────────────────────────────┐
#  │  Project      :  thunderFF                                       │
#  │  Module       :  thunderFF_pb2                                   │
#  │  Author       :  RAFIN TxT                                       │
#  │  Protobuf Ver :  7.35.1                                          │
#  │  Language     :  Python                                          │
#  │  Status       :  Auto-generated — DO NOT EDIT                    │
#  └──────────────────────────────────────────────────────────────────┘
#
#  © RAFIN TxT — All rights reserved.
#
"""RAFIN TxT — thunderFF Protocol Buffer Module.

Premium Edition — auto-generated protocol buffer code.
Source: thunderFF.proto
"""
from google.protobuf import descriptor as _descriptor
from google.protobuf import descriptor_pool as _descriptor_pool
from google.protobuf import runtime_version as _runtime_version
from google.protobuf import symbol_database as _symbol_database
from google.protobuf.internal import builder as _builder
try:
    _runtime_version.ValidateProtobufRuntimeVersion(
        _runtime_version.Domain.PUBLIC,
        7,
        35,
        1,
        '',
        'thunderFF.proto'
    )
except Exception:
    pass
# @@protoc_insertion_point(imports)

_sym_db = _symbol_database.Default()




DESCRIPTOR = _descriptor_pool.Default().AddSerializedFile(b'\n\x0fthunderFF.proto\"\x87\x0b\n\rMajorLoginReq\x12\x12\n\nevent_time\x18\x03 \x01(\t\x12\x11\n\tgame_name\x18\x04 \x01(\t\x12\x13\n\x0bplatform_id\x18\x05 \x01(\x05\x12\x16\n\x0e\x63lient_version\x18\x07 \x01(\t\x12\x17\n\x0fsystem_software\x18\x08 \x01(\t\x12\x17\n\x0fsystem_hardware\x18\t \x01(\t\x12\x18\n\x10telecom_operator\x18\n \x01(\t\x12\x14\n\x0cnetwork_type\x18\x0b \x01(\t\x12\x14\n\x0cscreen_width\x18\x0c \x01(\r\x12\x15\n\rscreen_height\x18\r \x01(\r\x12\x12\n\nscreen_dpi\x18\x0e \x01(\t\x12\x19\n\x11processor_details\x18\x0f \x01(\t\x12\x0e\n\x06memory\x18\x10 \x01(\r\x12\x14\n\x0cgpu_renderer\x18\x11 \x01(\t\x12\x13\n\x0bgpu_version\x18\x12 \x01(\t\x12\x18\n\