"""Tra cứu giao dịch theo mã cho tổng đài chăm sóc khách hàng ví MoMo."""


def normalize(code):
    """Có sẵn. Chuẩn hóa mã giao dịch: bỏ khoảng trắng hai đầu, đổi sang chữ in hoa."""
    return code.strip().upper()


def find_transaction(codes, target, index=0):
    """Vị trí (bắt đầu từ 0) của giao dịch đầu tiên, tính từ vị trí index, có mã bằng target sau khi chuẩn hóa; không có thì -1."""
    # Cơ sở 1: đã đi hết danh sách (hoặc danh sách rỗng) -> không tìm thấy
    if index >= len(codes):
        return -1
    # Cơ sở 2: giao dịch tại vị trí index khớp -> trả về chính vị trí này
    if normalize(codes[index]) == normalize(target):
        return index
    # Phần ghép: kết quả của bài toán nhỏ hơn (từ index + 1) chính là kết quả cần tìm
    return find_transaction(codes, target, index + 1)


def count_matches(codes, target, index=0):
    """Số giao dịch, tính từ vị trí index, có mã bằng target sau khi chuẩn hóa."""
    # Cơ sở: hết danh sách -> không còn giao dịch nào để đếm
    if index >= len(codes):
        return 0
    # Giao dịch hiện tại có khớp không: 1 nếu khớp, 0 nếu không
    current_match = 1 if normalize(codes[index]) == normalize(target) else 0
    # Phần ghép: kết quả hiện tại cộng với số khớp ở phần còn lại
    return current_match + count_matches(codes, target, index + 1)


def search_message(codes, target):
    """Thông báo cho nhân viên tổng đài."""
    clean_target = normalize(target)

    # Bẫy 4: mã cần tìm trống (chỉ có khoảng trắng)
    if clean_target == "":
        return "Mã giao dịch trống, vui lòng nhập lại."

    position = find_transaction(codes, clean_target)
    if position == -1:
        return f"Không tìm thấy giao dịch {clean_target}."

    # Dòng đầu tiên đã ở position, nên chỉ cần đếm từ position trở đi
    total = count_matches(codes, clean_target, position)
    line_number = position + 1  # đổi từ chỉ số 0 sang số dòng đánh từ 1
    if total > 1:
        return (f"Tìm thấy {clean_target} ở dòng {line_number} "
                f"(mã xuất hiện {total} lần, cần kiểm tra trùng).")
    return f"Tìm thấy {clean_target} ở dòng {line_number}."


if __name__ == "__main__":
    codes = ["MM2401", " mm2402", "MM2403 ", "MM2402", "MM2405"]
    print(search_message(codes, "MM2403"))
    print(search_message(codes, "mm2405 "))
    print(search_message(codes, "MM2402"))
    print(search_message(codes, "MM9999"))
    print(search_message([], "MM2401"))
    print(search_message(codes, "   "))