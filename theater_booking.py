from abc import ABC, abstractmethod


class Auditorium:
    def __init__(self, auditorium_number: int, event_id: int, capacity: int) -> None:
        self.auditorium_number = auditorium_number
        self.event_id = event_id
        self.capacity = capacity


class BookingConclusion:
    def __init__(self, auditorium_number: int, booking_confirmed: bool) -> None:
        self.auditorium_number = auditorium_number
        self.booking_confirmed = booking_confirmed


class IRepo(ABC):
    @abstractmethod
    def register_event_in_auditorium(self, auditorium_number: int, event_id: int, capacity: int) -> None:
        pass

    @abstractmethod
    def get_number_of_seats_books_or_under_booking_for_event(self, event_id: int) -> int:
        pass

    @abstractmethod
    def add_under_booking(self, event_id: int, user_id: int) -> None:
        pass

    @abstractmethod
    def remove_under_booking(self, event_id: int, user_id: int) -> None:
        pass

    @abstractmethod
    def add_successful_booking(self, event_id: int, user_id: int) -> None:
        pass

    @abstractmethod
    def get_auditorium_details_for_event(self, event_id: int) -> Auditorium:
        pass


class IBookingService(ABC):
    @abstractmethod
    def start_booking_process(self, event_id: int, user_id: int) -> bool:
        pass

    @abstractmethod
    def confirm_booking_status(self, event_id: int, user_id: int, booking_successful: bool) -> BookingConclusion:
        pass


# Body

class BookingService(IBookingService):
    def __init__(self, repo: IRepo) -> None:
        self.repo = repo

    def start_booking_process(self, event_id: int, user_id: int) -> bool:
        auditorium = self.repo.get_auditorium_details_for_event(event_id)
        seats_taken = self.repo.get_number_of_seats_books_or_under_booking_for_event(event_id)
        if seats_taken < auditorium.capacity:
            self.repo.add_under_booking(event_id, user_id)
            return True
        return False

    def confirm_booking_status(self, event_id: int, user_id: int, booking_successful: bool) -> BookingConclusion:
        self.repo.remove_under_booking(event_id, user_id)
        if booking_successful:
            self.repo.add_successful_booking(event_id, user_id)
        auditorium = self.repo.get_auditorium_details_for_event(event_id)
        return BookingConclusion(auditorium.auditorium_number, booking_successful)


class Repo(IRepo):
    def __init__(self) -> None:
        self._events: dict[int, Auditorium] = {}
        self._under_bookings: dict[int, set] = {}
        self._successful_bookings: dict[int, set] = {}

    def register_event_in_auditorium(self, auditorium_number: int, event_id: int, capacity: int) -> None:
        self._events[event_id] = Auditorium(auditorium_number, event_id, capacity)
        self._under_bookings[event_id] = set()
        self._successful_bookings[event_id] = set()

    def get_number_of_seats_books_or_under_booking_for_event(self, event_id: int) -> int:
        return len(self._under_bookings.get(event_id, set())) + len(self._successful_bookings.get(event_id, set()))

    def add_under_booking(self, event_id: int, user_id: int) -> None:
        self._under_bookings.setdefault(event_id, set()).add(user_id)

    def remove_under_booking(self, event_id: int, user_id: int) -> None:
        self._under_bookings.get(event_id, set()).discard(user_id)

    def add_successful_booking(self, event_id: int, user_id: int) -> None:
        self._successful_bookings.setdefault(event_id, set()).add(user_id)

    def get_auditorium_details_for_event(self, event_id: int) -> Auditorium:
        return self._events[event_id]


# Tail

if __name__ == "__main__":
    import sys
    data = sys.stdin.read().split('\n')
    idx = 0

    n = int(data[idx]); idx += 1
    event_ids = list(map(int, data[idx].split())); idx += 1
    capacities = list(map(int, data[idx].split())); idx += 1
    total_requests = int(data[idx]); idx += 1

    repo = Repo()
    for i in range(n):
        repo.register_event_in_auditorium(i, event_ids[i], capacities[i])

    service = BookingService(repo)

    output = []
    for _ in range(total_requests):
        parts = data[idx].split(); idx += 1
        if parts[0] == 'startBookingProcess':
            event_id, user_id = int(parts[1]), int(parts[2])
            result = service.start_booking_process(event_id, user_id)
            output.append('true' if result else 'false')
        elif parts[0] == 'confirmBookingStatus':
            event_id, user_id = int(parts[1]), int(parts[2])
            booking_successful = parts[3].lower() == 'true'
            conclusion = service.confirm_booking_status(event_id, user_id, booking_successful)
            if conclusion.booking_confirmed:
                output.append(f'successful {conclusion.auditorium_number}')
            else:
                output.append(f'unsuccessful {conclusion.auditorium_number}')

    print('\n'.join(output))
