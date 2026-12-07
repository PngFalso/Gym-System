from abc import ABC, abstractmethod


class UsuarioCreator(ABC):

    @abstractmethod
    def criar_usuario(self, dados):
        pass

