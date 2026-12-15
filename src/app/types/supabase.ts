export type Database = {
  // Allows to automatically instantiate createClient with right options
  // instead of createClient<Database, { PostgrestVersion: 'XX' }>(URL, KEY)
  __InternalSupabase: {
    PostgrestVersion: '14.18';
  };
  public: {
    Tables: {
      clothing: {
        Row: {
          family_id: string | null;
          layer: string;
          name: string;
          pk: number;
          size: string | null;
          size_system: string | null;
          type: string;
          warmth: number;
        };
        Insert: {
          family_id?: string | null;
          layer: string;
          name: string;
          pk?: number;
          size?: string | null;
          size_system?: string | null;
          type: string;
          warmth: number;
        };
        Update: {
          family_id?: string | null;
          layer?: string;
          name?: string;
          pk?: number;
          size?: string | null;
          size_system?: string | null;
          type?: string;
          warmth?: number;
        };
        Relationships: [
          {
            foreignKeyName: 'clothing_family_id_fkey';
            columns: ['family_id'];
            isOneToOne: false;
            referencedRelation: 'families';
            referencedColumns: ['id'];
          },
        ];
      };
      clothing_comments: {
        Row: {
          id: number;
          clothing_pk: number;
          family_id: string;
          user_id: string;
          content: string;
          created_at: string;
        };
        Insert: {
          id?: number;
          clothing_pk: number;
          family_id: string;
          user_id: string;
          content: string;
          created_at?: string;
        };
        Update: {
          id?: number;
          clothing_pk?: number;
          family_id?: string;
          user_id?: string;
          content?: string;
          created_at?: string;
        };
        Relationships: [
          {
            foreignKeyName: 'clothing_comments_clothing_pk_fkey';
            columns: ['clothing_pk'];
            isOneToOne: false;
            referencedRelation: 'clothing';
            referencedColumns: ['pk'];
          },
          {
            foreignKeyName: 'clothing_comments_family_id_fkey';
            columns: ['family_id'];
            isOneToOne: false;
            referencedRelation: 'families';
            referencedColumns: ['id'];
          },
        ];
      };
      clothing_season: {
        Row: {
          clothing_pk: number;
          season: string;
        };
        Insert: {
          clothing_pk: number;
          season: string;
        };
        Update: {
          clothing_pk?: number;
          season?: string;
        };
        Relationships: [
          {
            foreignKeyName: 'clothing_season_clothing_pk_fkey';
            columns: ['clothing_pk'];
            isOneToOne: false;
            referencedRelation: 'clothing';
            referencedColumns: ['pk'];
          },
        ];
      };
      clothing_weather: {
        Row: {
          clothing_pk: number;
          weather: string;
        };
        Insert: {
          clothing_pk: number;
          weather: string;
        };
        Update: {
          clothing_pk?: number;
          weather?: string;
        };
        Relationships: [
          {
            foreignKeyName: 'clothing_weather_clothing_pk_fkey';
            columns: ['clothing_pk'];
            isOneToOne: false;
            referencedRelation: 'clothing';
            referencedColumns: ['pk'];
          },
        ];
      };
      families: {
        Row: {
          created_at: string;
          created_by: string;
          id: string;
          name: string;
        };
        Insert: {
          created_at?: string;
          created_by: string;
          id?: string;
          name: string;
        };
        Update: {
          created_at?: string;
          created_by?: string;
          id?: string;
          name?: string;
        };
        Relationships: [];
      };
      family_activity: {
        Row: {
          action: string;
          actor_id: string | null;
          after_data: JSON | null;
          before_data: JSON | null;
          entity_id: string | null;
          entity_type: string;
          family_id: string;
          id: number;
          occurred_at: string;
        };
        Insert: {
          action: string;
          actor_id?: string | null;
          after_data?: JSON | null;
          before_data?: JSON | null;
          entity_id?: string | null;
          entity_type: string;
          family_id: string;
          id?: never;
          occurred_at?: string;
        };
        Update: {
          action?: string;
          actor_id?: string | null;
          after_data?: JSON | null;
          before_data?: JSON | null;
          entity_id?: string | null;
          entity_type?: string;
          family_id?: string;
          id?: never;
          occurred_at?: string;
        };
        Relationships: [
          {
            foreignKeyName: 'family_activity_family_id_fkey';
            columns: ['family_id'];
            isOneToOne: false;
            referencedRelation: 'families';
            referencedColumns: ['id'];
          },
        ];
      };
      family_invites: {
        Row: {
          accepted_at: string | null;
          accepted_by: string | null;
          created_at: string;
          expires_at: string;
          family_id: string;
          id: string;
          invited_by: string;
          invited_email: string;
          token_hash: string;
        };
        Insert: {
          accepted_at?: string | null;
          accepted_by?: string | null;
          created_at?: string;
          expires_at: string;
          family_id: string;
          id?: string;
          invited_by: string;
          invited_email: string;
          token_hash: string;
        };
        Update: {
          accepted_at?: string | null;
          accepted_by?: string | null;
          created_at?: string;
          expires_at?: string;
          family_id?: string;
          id?: string;
          invited_by?: string;
          invited_email?: string;
          token_hash?: string;
        };
        Relationships: [
          {
            foreignKeyName: 'family_invites_family_id_fkey';
            columns: ['family_id'];
            isOneToOne: false;
            referencedRelation: 'families';
            referencedColumns: ['id'];
          },
        ];
      };
      family_join_requests: {
        Row: {
          decided_at: string | null;
          decided_by: string | null;
          family_id: string;
          id: string;
          invite_id: string;
          requested_at: string;
          status: string;
          user_id: string;
        };
        Insert: {
          decided_at?: string | null;
          decided_by?: string | null;
          family_id: string;
          id?: string;
          invite_id: string;
          requested_at?: string;
          status?: string;
          user_id: string;
        };
        Update: {
          decided_at?: string | null;
          decided_by?: string | null;
          family_id?: string;
          id?: string;
          invite_id?: string;
          requested_at?: string;
          status?: string;
          user_id?: string;
        };
        Relationships: [
          {
            foreignKeyName: 'family_join_requests_family_id_fkey';
            columns: ['family_id'];
            isOneToOne: false;
            referencedRelation: 'families';
            referencedColumns: ['id'];
          },
          {
            foreignKeyName: 'family_join_requests_invite_id_fkey';
            columns: ['invite_id'];
            isOneToOne: false;
            referencedRelation: 'family_invites';
            referencedColumns: ['id'];
          },
        ];
      };
      family_members: {
        Row: {
          family_id: string;
          joined_at: string;
          member_role: string;
          user_id: string;
        };
        Insert: {
          family_id: string;
          joined_at?: string;
          member_role?: string;
          user_id: string;
        };
        Update: {
          family_id?: string;
          joined_at?: string;
          member_role?: string;
          user_id?: string;
        };
        Relationships: [
          {
            foreignKeyName: 'family_members_family_id_fkey';
            columns: ['family_id'];
            isOneToOne: false;
            referencedRelation: 'families';
            referencedColumns: ['id'];
          },
        ];
      };
      profile: {
        Row: {
          family_id: string | null;
          name: string;
          pk: number;
          user_id: string;
        };
        Insert: {
          family_id?: string | null;
          name: string;
          pk?: number;
          user_id?: string;
        };
        Update: {
          family_id?: string | null;
          name?: string;
          pk?: number;
          user_id?: string;
        };
        Relationships: [
          {
            foreignKeyName: 'profile_family_id_fkey';
            columns: ['family_id'];
            isOneToOne: false;
            referencedRelation: 'families';
            referencedColumns: ['id'];
          },
        ];
      };
    };
    Views: {
      [_ in never]: never;
    };
    Functions: {
      accept_family_invite: { Args: { p_token_hash: string }; Returns: string };
      accept_family_invite_from_link: {
        Args: { p_token_hash: string };
        Returns: string;
      };
      approve_family_join_request: {
        Args: { p_request_id: string };
        Returns: string;
      };
      create_family: { Args: { p_name: string }; Returns: string };
      create_family_invite_for_owner: {
        Args: {
          p_email: string;
          p_expires_at: string;
          p_family_id: string;
          p_token_hash: string;
        };
        Returns: string;
      };
      create_family_invite: {
        Args: {
          p_email: string;
          p_expires_at: string;
          p_family_id: string;
          p_token_hash: string;
        };
        Returns: string;
      };
      get_my_family_ids: { Args: never; Returns: string[] };
      is_family_admin: { Args: { target_family: string }; Returns: boolean };
      is_family_member: { Args: { target_family: string }; Returns: boolean };
      list_family_join_requests: {
        Args: { p_family_id: string };
        Returns: {
          request_id: string;
          requester_email: string;
          requester_name: string | null;
          requested_at: string;
          user_id: string;
        }[];
      };
      reject_family_join_request: {
        Args: { p_request_id: string };
        Returns: undefined;
      };
      request_family_join: {
        Args: { p_token_hash: string };
        Returns: string;
      };
      set_family_member_role: {
        Args: { p_family_id: string; p_role: string; p_user_id: string };
        Returns: undefined;
      };
    };
    Enums: {
      [_ in never]: never;
    };
    CompositeTypes: {
      [_ in never]: never;
    };
  };
};

type DatabaseWithoutInternals = Omit<Database, '__InternalSupabase'>;

type DefaultSchema = DatabaseWithoutInternals[Extract<
  keyof Database,
  'public'
>];

export type Tables<
  DefaultSchemaTableNameOrOptions extends
    | keyof (DefaultSchema['Tables'] & DefaultSchema['Views'])
    | { schema: keyof DatabaseWithoutInternals },
  TableName extends DefaultSchemaTableNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals;
  }
    ? keyof (DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions['schema']]['Tables'] &
        DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions['schema']]['Views'])
    : never = never,
> = DefaultSchemaTableNameOrOptions extends {
  schema: keyof DatabaseWithoutInternals;
}
  ? (DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions['schema']]['Tables'] &
      DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions['schema']]['Views'])[TableName] extends {
      Row: infer R;
    }
    ? R
    : never
  : DefaultSchemaTableNameOrOptions extends keyof (DefaultSchema['Tables'] &
        DefaultSchema['Views'])
    ? (DefaultSchema['Tables'] &
        DefaultSchema['Views'])[DefaultSchemaTableNameOrOptions] extends {
        Row: infer R;
      }
      ? R
      : never
    : never;

export type TablesInsert<
  DefaultSchemaTableNameOrOptions extends
    | keyof DefaultSchema['Tables']
    | { schema: keyof DatabaseWithoutInternals },
  TableName extends DefaultSchemaTableNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals;
  }
    ? keyof DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions['schema']]['Tables']
    : never = never,
> = DefaultSchemaTableNameOrOptions extends {
  schema: keyof DatabaseWithoutInternals;
}
  ? DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions['schema']]['Tables'][TableName] extends {
      Insert: infer I;
    }
    ? I
    : never
  : DefaultSchemaTableNameOrOptions extends keyof DefaultSchema['Tables']
    ? DefaultSchema['Tables'][DefaultSchemaTableNameOrOptions] extends {
        Insert: infer I;
      }
      ? I
      : never
    : never;

export type TablesUpdate<
  DefaultSchemaTableNameOrOptions extends
    | keyof DefaultSchema['Tables']
    | { schema: keyof DatabaseWithoutInternals },
  TableName extends DefaultSchemaTableNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals;
  }
    ? keyof DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions['schema']]['Tables']
    : never = never,
> = DefaultSchemaTableNameOrOptions extends {
  schema: keyof DatabaseWithoutInternals;
}
  ? DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions['schema']]['Tables'][TableName] extends {
      Update: infer U;
    }
    ? U
    : never
  : DefaultSchemaTableNameOrOptions extends keyof DefaultSchema['Tables']
    ? DefaultSchema['Tables'][DefaultSchemaTableNameOrOptions] extends {
        Update: infer U;
      }
      ? U
      : never
    : never;

export type Enums<
  DefaultSchemaEnumNameOrOptions extends
    | keyof DefaultSchema['Enums']
    | { schema: keyof DatabaseWithoutInternals },
  EnumName extends DefaultSchemaEnumNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals;
  }
    ? keyof DatabaseWithoutInternals[DefaultSchemaEnumNameOrOptions['schema']]['Enums']
    : never = never,
> = DefaultSchemaEnumNameOrOptions extends {
  schema: keyof DatabaseWithoutInternals;
}
  ? DatabaseWithoutInternals[DefaultSchemaEnumNameOrOptions['schema']]['Enums'][EnumName]
  : DefaultSchemaEnumNameOrOptions extends keyof DefaultSchema['Enums']
    ? DefaultSchema['Enums'][DefaultSchemaEnumNameOrOptions]
    : never;

export type CompositeTypes<
  PublicCompositeTypeNameOrOptions extends
    | keyof DefaultSchema['CompositeTypes']
    | { schema: keyof DatabaseWithoutInternals },
  CompositeTypeName extends PublicCompositeTypeNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals;
  }
    ? keyof DatabaseWithoutInternals[PublicCompositeTypeNameOrOptions['schema']]['CompositeTypes']
    : never = never,
> = PublicCompositeTypeNameOrOptions extends {
  schema: keyof DatabaseWithoutInternals;
}
  ? DatabaseWithoutInternals[PublicCompositeTypeNameOrOptions['schema']]['CompositeTypes'][CompositeTypeName]
  : PublicCompositeTypeNameOrOptions extends keyof DefaultSchema['CompositeTypes']
    ? DefaultSchema['CompositeTypes'][PublicCompositeTypeNameOrOptions]
    : never;

export const Constants = {
  public: {
    Enums: {},
  },
} as const;
